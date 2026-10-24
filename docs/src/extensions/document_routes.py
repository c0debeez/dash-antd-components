"""Keep Dash's HTML shell usable while reporting real document HTTP statuses."""

from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send


class DocumentRoutingMiddleware:
    def __init__(self, app: ASGIApp, page_paths: frozenset[str], route_prefix: str = "") -> None:
        self.app = app
        self.page_paths = frozenset(path.rstrip("/") or "/" for path in page_paths)
        self.catch_all = {"{path:path}", "/{path:path}", f"{route_prefix}/{{path:path}}"}

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http" or scope.get("method") not in {"GET", "HEAD"}:
            await self.app(scope, receive, send)
            return

        async def send_document(message: Message) -> None:
            if message["type"] == "http.response.start" and message["status"] == 200:
                route_path = getattr(scope.get("route"), "path", None)
                content_type = Headers(raw=message.get("headers", [])).get("content-type", "").partition(";")[0].strip().lower()
                path = scope.get("path", "").rstrip("/") or "/"
                if route_path in self.catch_all and content_type == "text/html" and path not in self.page_paths:
                    message = {**message, "status": 404}
            await send(message)

        await self.app(scope, receive, send_document)
