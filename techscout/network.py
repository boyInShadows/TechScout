"""Bounded HTTPS calls to fixed service hosts, with secret-safe errors."""

import json
from urllib.error import HTTPError, URLError
from urllib.parse import urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener


MAX_BYTES = 2 * 1024 * 1024
ALLOWED_HOSTS = {"api.telegram.org", "api.github.com", "hnrss.org", "hacker-news.firebaseio.com"}


class RemoteError(Exception):
    def __init__(self, message, *, definite=False, retry_after=10, status_code=None):
        super().__init__(message)
        self.definite = definite
        self.retry_after = retry_after
        self.status_code = status_code


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        raise RemoteError("Service redirect refused")


def request(url, *, payload=None, headers=None, timeout=30):
    try:
        parts = urlsplit(url)
        valid = (parts.scheme == "https" and parts.hostname in ALLOWED_HOSTS
                 and not parts.username and not parts.password and parts.port in (None, 443))
    except ValueError:
        valid = False
    if not valid:
        raise RemoteError("Request must target a built-in HTTPS service")
    request_headers = {"User-Agent": "TechScout/0.1 (personal technology digest)", **(headers or {})}
    data = None
    if payload is not None:
        data = json.dumps(payload).encode()
        request_headers["Content-Type"] = "application/json"
    req = Request(url, data=data, headers=request_headers)
    try:
        with build_opener(NoRedirects()).open(req, timeout=timeout) as response:
            body = response.read(MAX_BYTES + 1)
            if len(body) > MAX_BYTES:
                raise RemoteError("Service response exceeds the size limit")
            return body
    except HTTPError as error:
        delay = error.headers.get("Retry-After", "10")
        delay = min(3600, max(1, int(delay))) if delay.isdigit() else 10
        code = error.code
        error.close()
        raise RemoteError(f"Service returned HTTP {code}", definite=400 <= code < 500,
                          retry_after=delay, status_code=code) from None
    except (URLError, TimeoutError, OSError):
        # Telegram embeds its token in the URL; never propagate the original exception.
        raise RemoteError("Service connection failed or timed out", retry_after=10) from None
