"""Keep other websites from driving the portal through the learner's browser."""
from __future__ import annotations

import ipaddress
from urllib.parse import urlsplit

from starlette.datastructures import Headers
from starlette.responses import PlainTextResponse
from starlette.types import ASGIApp, Receive, Scope, Send

SAFE_METHODS = ("GET", "HEAD", "OPTIONS")


def _hostname(host: str) -> str:
    try:
        return (urlsplit(f"//{host}").hostname or "").lower()
    except ValueError:
        return ""


def _is_ip(hostname: str) -> bool:
    try:
        ipaddress.ip_address(hostname)
    except ValueError:
        return False
    return True


class OriginGuard:
    """Rejects unknown Host names, and cross-origin writes and WebSockets.

    DNS rebinding needs a hostname, so any IP address is allowed. That keeps
    `--host 0.0.0.0` usable from another machine by address.
    """

    def __init__(self, app: ASGIApp, allowed_hosts: tuple[str, ...] = ()):
        self.app = app
        self.allowed_hosts = {"localhost", *allowed_hosts}

    def _refusal(self, scope: Scope) -> str | None:
        headers = Headers(scope=scope)
        host = headers.get("host", "").lower()
        name = _hostname(host)
        if name not in self.allowed_hosts and not _is_ip(name):
            return "Unknown host name. Add it to DEVLAB_ALLOWED_HOSTS to use it."
        # Browsers always send Origin on these requests; curl and scripts do not.
        origin = headers.get("origin")
        writes = scope["type"] == "websocket" or scope["method"] not in SAFE_METHODS
        if writes and origin is not None and origin.lower().partition("://")[2] != host:
            return "Cross-origin request blocked."
        return None

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        refusal = self._refusal(scope) if scope["type"] in ("http", "websocket") else None
        if refusal is None:
            await self.app(scope, receive, send)
        elif scope["type"] == "websocket":
            await send({"type": "websocket.close", "code": 4403, "reason": refusal})
        else:
            await PlainTextResponse(refusal, status_code=403)(scope, receive, send)
