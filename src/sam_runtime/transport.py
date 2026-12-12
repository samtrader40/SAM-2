"""Bounded HTTP transport that connects to validated, pinned DNS addresses."""
from dataclasses import dataclass
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
import math
import http.client
import ipaddress
import socket
import ssl
import time
from threading import Event
from urllib.parse import urljoin, urlsplit

from .security import UnsafeDestination, resolve_public_target


class FetchError(RuntimeError):
    def __init__(self, failure_class: str, safe_message: str,
                 retry_after_seconds: int | None = None):
        super().__init__(safe_message)
        self.failure_class = failure_class
        self.safe_message = safe_message
        self.retry_after_seconds = retry_after_seconds


def parse_retry_after(value: str | None, *, now: datetime | None = None,
                      max_seconds: int = 3600) -> int | None:
    if not value or len(value) > 128 or not 0 <= max_seconds <= 86400:
        return None
    value = value.strip()
    if value.isdecimal():
        return min(int(value), max_seconds)
    try:
        target = parsedate_to_datetime(value)
        if target.tzinfo is None:
            return None
        current = now or datetime.now(timezone.utc)
        seconds = math.ceil((target - current).total_seconds())
        return min(max(0, seconds), max_seconds)
    except (TypeError, ValueError, OverflowError):
        return None


@dataclass(frozen=True)
class FetchResult:
    status: int
    url: str
    headers: dict[str, str]
    body: bytes


class _PinnedHTTP(http.client.HTTPConnection):
    def __init__(self, host, port, pinned_ip, timeout):
        super().__init__(host, port, timeout=timeout)
        self.pinned_ip = pinned_ip

    def connect(self):
        self.sock = socket.create_connection((self.pinned_ip, self.port), self.timeout)
        peer = ipaddress.ip_address(self.sock.getpeername()[0].split("%", 1)[0])
        if peer != ipaddress.ip_address(self.pinned_ip):
            self.close()
            raise FetchError("unsafe_destination", "Connected peer did not match validated address")


class _PinnedHTTPS(_PinnedHTTP):
    def connect(self):
        raw = socket.create_connection((self.pinned_ip, self.port), self.timeout)
        peer = ipaddress.ip_address(raw.getpeername()[0].split("%", 1)[0])
        if peer != ipaddress.ip_address(self.pinned_ip):
            raw.close()
            raise FetchError("unsafe_destination", "Connected peer did not match validated address")
        try:
            self.sock = ssl.create_default_context().wrap_socket(raw, server_hostname=self.host)
        except Exception:
            raw.close()
            raise


def fetch_bounded(url: str, *, max_bytes: int, timeout_seconds: int,
                  max_redirects: int = 3, etag: str | None = None,
                  last_modified: str | None = None, allow_http: bool = False,
                  resolver=None, cancel_event: Event | None = None) -> FetchResult:
    if not 1024 <= max_bytes <= 104857600:
        raise ValueError("max_bytes must be between 1 KiB and 100 MiB")
    if not 1 <= timeout_seconds <= 300 or not 0 <= max_redirects <= 5:
        raise ValueError("invalid fetch timeout or redirect limit")
    started = time.monotonic()
    current = url
    headers = {"User-Agent": "SAM-2-Collector/1.0", "Accept": "application/atom+xml, application/rss+xml, application/xml, text/xml;q=0.9",
               "Accept-Encoding": "identity", "Connection": "close"}
    if etag:
        headers["If-None-Match"] = etag[:1024]
    if last_modified:
        headers["If-Modified-Since"] = last_modified[:256]

    for hop in range(max_redirects + 1):
        if cancel_event is not None and cancel_event.is_set():
            raise FetchError("transient_network", "Worker shutdown interrupted source retrieval")
        target = resolve_public_target(current, **({"allow_http": allow_http} if resolver is None else {"allow_http": allow_http, "resolver": resolver}))
        remaining = timeout_seconds - (time.monotonic() - started)
        if remaining <= 0:
            raise FetchError("timeout", "Overall request deadline exceeded")
        connection_type = _PinnedHTTPS if target.scheme == "https" else _PinnedHTTP
        conn = None
        response = None
        last_error = None
        for address in target.addresses:
            if cancel_event is not None and cancel_event.is_set():
                raise FetchError("transient_network", "Worker shutdown interrupted source retrieval")
            try:
                conn = connection_type(target.host, target.port, address, min(remaining, 15))
                conn.request("GET", target.path_and_query, headers=headers)
                response = conn.getresponse()
                break
            except (socket.timeout, TimeoutError) as exc:
                if conn:
                    conn.close()
                raise FetchError("timeout", "Source connection timed out") from exc
            except ssl.SSLError as exc:
                if conn:
                    conn.close()
                raise FetchError("tls_validation", "TLS certificate or handshake validation failed") from exc
            except FetchError:
                if conn:
                    conn.close()
                raise
            except (OSError, http.client.HTTPException) as exc:
                last_error = exc
                if conn:
                    conn.close()
                conn = None
        if response is None or conn is None:
            if isinstance(last_error, FetchError):
                raise last_error
            raise FetchError("transient_network", "Connection to source failed") from last_error
        try:
            if cancel_event is not None and cancel_event.is_set():
                raise FetchError("transient_network", "Worker shutdown interrupted source retrieval")
            response_headers = {k.lower(): v for k, v in response.getheaders()}
            if response.status in {301, 302, 303, 307, 308}:
                location = response_headers.get("location")
                response.read(0)
                conn.close()
                if not location or hop >= max_redirects:
                    raise FetchError("unsafe_redirect", "Redirect limit or missing location")
                next_url = urljoin(current, location)
                if current.lower().startswith("https://") and not next_url.lower().startswith("https://"):
                    raise FetchError("unsafe_redirect", "HTTPS downgrade redirect refused")
                next_host = urlsplit(next_url).hostname
                if next_host and next_host.lower().rstrip(".") != target.host:
                    headers.pop("If-None-Match", None)
                    headers.pop("If-Modified-Since", None)
                current = next_url
                continue
            if response.status == 304:
                return FetchResult(response.status, current, response_headers, b"")
            if response.status == 429:
                raise FetchError(
                    "rate_limited", "Source rate limit requested a pause",
                    parse_retry_after(response_headers.get("retry-after")),
                )
            if response.status == 503:
                raise FetchError(
                    "transient_network", "Source temporarily unavailable",
                    parse_retry_after(response_headers.get("retry-after")),
                )
            if response.status < 200 or response.status >= 300:
                raise FetchError("http_status", "Source returned a non-success HTTP status")
            content_length = response_headers.get("content-length")
            if content_length:
                try:
                    if int(content_length) > max_bytes:
                        raise FetchError("response_too_large", "Response exceeds configured size limit")
                except ValueError:
                    raise FetchError("invalid_response", "Invalid response length header")
            content_encoding = response_headers.get("content-encoding", "identity").lower().strip()
            if content_encoding not in ("", "identity"):
                raise FetchError("unsupported_content_encoding", "Compressed source responses are not accepted")
            content_type = response_headers.get("content-type", "").lower()
            if not any(x in content_type for x in ("xml", "rss", "atom")):
                raise FetchError("unsupported_content_type", "Response is not an XML feed")
            body = bytearray()
            while True:
                if cancel_event is not None and cancel_event.is_set():
                    raise FetchError("transient_network", "Worker shutdown interrupted source retrieval")
                if time.monotonic() - started > timeout_seconds:
                    raise FetchError("timeout", "Overall request deadline exceeded")
                sock = getattr(conn, "sock", None)
                if sock is not None:
                    sock.settimeout(max(0.1, timeout_seconds - (time.monotonic() - started)))
                chunk = response.read(min(65536, max_bytes + 1 - len(body)))
                if not chunk:
                    break
                body.extend(chunk)
                if len(body) > max_bytes:
                    raise FetchError("response_too_large", "Response exceeds configured size limit")
            return FetchResult(response.status, current, response_headers, bytes(body))
        finally:
            conn.close()
    raise FetchError("unsafe_redirect", "Redirect limit exceeded")
