"""Production WSGI entrypoint for the authenticated reviewer API.

Gunicorn is required. Non-loopback binding is allowed only behind an explicitly
trusted TLS-terminating reverse proxy; forwarded headers are trusted only from
the configured proxy addresses.
"""
from __future__ import annotations

import ipaddress
import os
from urllib.parse import urlsplit

from sam_runtime.config import Settings
from sam_runtime.reviewer_api import ReviewAPI, _MAX_BODY


class ReviewerSecurityMiddleware:
    def __init__(self, app, *, require_https=False):
        self.app = app
        self.require_https = require_https
        self.allowed_hosts = {
            value.strip().lower() for value in os.getenv("SAM_REVIEW_ALLOWED_HOSTS", "").split(",")
            if value.strip()
        }

    def __call__(self, environ, start_response):
        method = environ.get("REQUEST_METHOD", "")
        path = environ.get("PATH_INFO", "")
        host_header = environ.get("HTTP_HOST", "")
        try:
            host = (urlsplit("//" + host_header).hostname or "").lower()
        except ValueError:
            host = ""
        length_raw = environ.get("CONTENT_LENGTH", "")
        transfer_encoding = environ.get("HTTP_TRANSFER_ENCODING", "")
        if method not in {"GET", "POST", "PATCH"}:
            return self._reject(start_response, "405 Method Not Allowed", "Method not allowed")
        if len(path) > 2048 or transfer_encoding:
            return self._reject(start_response, "400 Bad Request", "Invalid request")
        if self.allowed_hosts and host not in self.allowed_hosts:
            return self._reject(start_response, "400 Bad Request", "Invalid host")
        if method in {"POST", "PATCH"}:
            if not length_raw or not length_raw.isdigit():
                return self._reject(start_response, "411 Length Required", "Content length required")
            if int(length_raw) > _MAX_BODY:
                return self._reject(start_response, "413 Payload Too Large", "Request too large")
            if environ.get("CONTENT_TYPE", "").split(";", 1)[0].strip().lower() != "application/json":
                return self._reject(start_response, "415 Unsupported Media Type", "JSON required")
        if self.require_https and environ.get("wsgi.url_scheme") != "https":
            return self._reject(start_response, "400 Bad Request", "HTTPS is required")
        origin = environ.get("HTTP_ORIGIN")
        if origin:
            try:
                origin_parts = urlsplit(origin)
            except ValueError:
                origin_parts = None
            if (not origin_parts or origin_parts.scheme != environ.get("wsgi.url_scheme")
                    or origin_parts.netloc.lower() != host_header.lower()):
                return self._reject(start_response, "403 Forbidden", "Cross-origin request rejected")

        def secured_start(status, headers, exc_info=None):
            headers = list(headers)
            additions = {
                "X-Content-Type-Options": "nosniff",
                "X-Frame-Options": "DENY",
                "Referrer-Policy": "no-referrer",
                "Permissions-Policy": "camera=(), microphone=(), geolocation=()",
                "Cache-Control": "no-store",
                "Content-Security-Policy": "default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; base-uri 'none'; frame-ancestors 'none'; form-action 'self'",
            }
            if environ.get("wsgi.url_scheme") == "https":
                additions["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
            existing = {key.lower() for key, _ in headers}
            headers.extend((key, value) for key, value in additions.items() if key.lower() not in existing)
            return start_response(status, headers, exc_info)

        return self.app(environ, secured_start)

    @staticmethod
    def _reject(start_response, status, message):
        body = ('{"error":"' + message + '"}').encode("utf-8")
        start_response(status, [
            ("Content-Type", "application/json; charset=utf-8"),
            ("Content-Length", str(len(body))),
            ("Cache-Control", "no-store"),
            ("X-Content-Type-Options", "nosniff"),
            ("X-Frame-Options", "DENY"),
        ])
        return [body]


def main():
    try:
        from gunicorn.app.base import BaseApplication
    except ImportError as exc:
        raise SystemExit("Gunicorn is required; install the project runtime dependencies") from exc

    settings = Settings.from_env()
    host = os.getenv("SAM_REVIEW_HOST", "127.0.0.1")
    port = int(os.getenv("SAM_REVIEW_PORT", "8080"))
    proxy_values = [x.strip() for x in os.getenv("SAM_REVIEW_TRUSTED_PROXY_IPS", "").split(",") if x.strip()]
    for value in proxy_values:
        try:
            ipaddress.ip_network(value, strict=False)
        except ValueError as exc:
            raise SystemExit("SAM_REVIEW_TRUSTED_PROXY_IPS must contain IP addresses or CIDRs") from exc

    loopback = host in {"127.0.0.1", "::1", "localhost"}
    allowed_hosts = [x.strip() for x in os.getenv("SAM_REVIEW_ALLOWED_HOSTS", "").split(",") if x.strip()]
    if not loopback:
        if os.getenv("SAM_REVIEW_ALLOW_INSECURE_BIND") != "1":
            raise SystemExit("Non-loopback binding requires SAM_REVIEW_ALLOW_INSECURE_BIND=1")
        if not proxy_values or not allowed_hosts:
            raise SystemExit("Non-loopback binding requires trusted proxy IPs and an explicit allowed-host list")
    if not allowed_hosts:
        allowed_hosts = ["localhost", "127.0.0.1", "::1"]
        os.environ["SAM_REVIEW_ALLOWED_HOSTS"] = ",".join(allowed_hosts)

    class Application(BaseApplication):
        def load_config(self):
            options = {
                "bind": f"{host}:{port}",
                "workers": int(os.getenv("SAM_REVIEW_WORKERS", "2")),
                "threads": int(os.getenv("SAM_REVIEW_THREADS", "4")),
                "timeout": 30,
                "graceful_timeout": 30,
                "accesslog": "-",
                "errorlog": "-",
                "forwarded_allow_ips": ",".join(proxy_values) if proxy_values else "127.0.0.1,::1",
                "worker_tmp_dir": "/dev/shm",
            }
            for key, value in options.items():
                self.cfg.set(key, value)

        def load(self):
            return ReviewerSecurityMiddleware(ReviewAPI(settings.database_url), require_https=not loopback)

    Application().run()


if __name__ == "__main__":
    main()
