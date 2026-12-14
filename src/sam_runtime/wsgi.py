"""Gunicorn WSGI factory for the authenticated reviewer API."""
from sam_runtime.config import Settings
from sam_runtime.reviewer_api import ReviewAPI
from sam_runtime.reviewer_server import ReviewerSecurityMiddleware
import os

def create_app():
    host=os.getenv("SAM_REVIEW_HOST","127.0.0.1")
    loopback=host in {"127.0.0.1","::1","localhost"}
    if not loopback:
        proxies=[x.strip() for x in os.getenv("SAM_REVIEW_TRUSTED_PROXY_IPS","").split(",") if x.strip()]
        hosts=[x.strip() for x in os.getenv("SAM_REVIEW_ALLOWED_HOSTS","").split(",") if x.strip()]
        if os.getenv("SAM_REVIEW_ALLOW_INSECURE_BIND")!="1" or not proxies or not hosts:
            raise RuntimeError("Public reviewer binding requires explicit trusted proxy IPs, allowed hosts and bind acknowledgement")
    return ReviewerSecurityMiddleware(ReviewAPI(Settings.from_env().database_url),require_https=not loopback)

app=create_app()
