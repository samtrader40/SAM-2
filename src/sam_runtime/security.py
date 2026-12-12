"""SSRF-resistant destination validation with DNS answer validation.

The transport must connect to the returned pinned address and verify its peer;
validating DNS here and resolving again in a generic HTTP client is forbidden.
"""
from dataclasses import dataclass
import ipaddress
import socket
from urllib.parse import urlsplit


class UnsafeDestination(ValueError):
    """The destination is outside the collection network policy."""


@dataclass(frozen=True)
class ResolvedTarget:
    scheme: str
    host: str
    port: int
    path_and_query: str
    addresses: tuple[str, ...]


def resolve_public_target(url: str, *, resolver=socket.getaddrinfo,
                          allow_http: bool = False) -> ResolvedTarget:
    if not isinstance(url, str) or not url or len(url) > 4096:
        raise UnsafeDestination("invalid URL length")
    if any(ord(ch) < 32 or ord(ch) == 127 for ch in url):
        raise UnsafeDestination("control characters are not allowed")
    try:
        parsed = urlsplit(url)
        scheme = parsed.scheme.lower()
        if scheme not in ({"https", "http"} if allow_http else {"https"}):
            raise UnsafeDestination("URL scheme is not allowed")
        if parsed.username is not None or parsed.password is not None:
            raise UnsafeDestination("URL credentials are not allowed")
        if parsed.fragment:
            raise UnsafeDestination("URL fragments are not allowed")
        raw_host = parsed.hostname
        if not raw_host:
            raise UnsafeDestination("URL hostname is required")
        try:
            literal = ipaddress.ip_address(raw_host)
        except ValueError:
            literal = None
        if literal is not None:
            raise UnsafeDestination("IP-literal destinations are not allowed")
        host = raw_host.rstrip(".").encode("idna").decode("ascii").lower()
        if not host or host == "localhost" or host.endswith((".localhost", ".local", ".internal")):
            raise UnsafeDestination("local hostnames are not allowed")
        port = parsed.port or (443 if scheme == "https" else 80)
        if port != (443 if scheme == "https" else 80):
            raise UnsafeDestination("destination port is not allowed")
        answers = resolver(host, port, type=socket.SOCK_STREAM)
    except UnsafeDestination:
        raise
    except (ValueError, UnicodeError, OSError, socket.gaierror) as exc:
        raise UnsafeDestination("URL parsing or DNS resolution failed") from exc

    addresses = []
    for answer in answers:
        address = answer[4][0].split("%", 1)[0]
        try:
            ip = ipaddress.ip_address(address)
        except ValueError as exc:
            raise UnsafeDestination("DNS returned an invalid address") from exc
        if (not ip.is_global or ip.is_private or ip.is_loopback or ip.is_link_local
                or ip.is_multicast or ip.is_reserved or ip.is_unspecified
                or getattr(ip, "ipv4_mapped", None) is not None
                or getattr(ip, "sixtofour", None) is not None
                or getattr(ip, "teredo", None) is not None):
            raise UnsafeDestination("DNS resolved to a non-public or special-purpose address")
        normalized = ip.compressed
        if normalized not in addresses:
            addresses.append(normalized)
    if not addresses:
        raise UnsafeDestination("DNS returned no usable addresses")
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query
    return ResolvedTarget(scheme, host, port, path, tuple(addresses))
