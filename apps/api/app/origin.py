"""Browser origin checks complement session-bound CSRF headers."""

from urllib.parse import urlsplit

from fastapi import Request


def source_origin(value: str) -> str | None:
    try:
        parts = urlsplit(value)
        if parts.scheme not in {"http", "https"} or not parts.hostname or parts.username or parts.password:
            return None
        port = parts.port
        host = parts.hostname.lower()
        if ":" in host:
            host = f"[{host}]"
        suffix = f":{port}" if port and port != (443 if parts.scheme == "https" else 80) else ""
        return f"{parts.scheme}://{host}{suffix}"
    except ValueError:
        return None


def origin_allowed(request: Request, allowed_origin: str) -> bool:
    if request.headers.get("sec-fetch-site") == "cross-site":
        return False
    expected = source_origin(allowed_origin)
    origin = request.headers.get("origin")
    if origin is not None:
        return origin.rstrip("/") == expected
    referer = request.headers.get("referer")
    if referer is not None:
        return source_origin(referer) == expected
    # CLI/API clients have no browser origin metadata; mutating session requests
    # still require CSRF. Host/forwarded headers never extend this allowlist.
    return True
