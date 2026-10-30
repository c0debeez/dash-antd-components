"""Trace WebSocket lifecycle without inspecting messages or credentials."""

from time import perf_counter
from uuid import uuid4

from loguru import logger
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from .init_logging import _client_addr, _safe_page_path


class WebSocketLoggingMiddleware:
    """Wrap Socket.IO and the forwarded Dash transport at their shared ASGI boundary."""

    def __init__(self, app: ASGIApp, *, access_log: bool = True) -> None:
        self.app = app
        self.access_log = access_log

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "websocket" or not self.access_log:
            await self.app(scope, receive, send)
            return

        started = perf_counter()
        accepted = False
        handshake_status: int | None = None
        close_code: int | None = None
        failed = False
        disconnected = False

        def log_handshake(status: int) -> None:
            level = "ERROR" if status >= 500 else "WARNING" if status >= 400 else "INFO"
            logger.bind(
                event="websocket_handshake",
                phase="start",
                request_kind="websocket",
                status=status,
                accepted=accepted,
                duration_ms=round((perf_counter() - started) * 1000, 2),
            ).log(level, "WebSocket handshake -> {}", status)

        async def receive_with_lifecycle() -> Message:
            nonlocal close_code, disconnected
            message = await receive()
            if message["type"] == "websocket.disconnect":
                disconnected = True
                if close_code is None:
                    close_code = message.get("code", 1005)
            return message

        async def send_with_lifecycle(message: Message) -> None:
            nonlocal accepted, handshake_status, close_code, disconnected
            await send(message)
            if message["type"] == "websocket.accept":
                accepted = True
                handshake_status = 101
                log_handshake(handshake_status)
            elif message["type"] == "websocket.close":
                close_code = message.get("code", 1000)
                disconnected = True
                if handshake_status is None:
                    handshake_status = 403
                    log_handshake(handshake_status)
            elif message["type"] == "websocket.http.response.start":
                handshake_status = int(message["status"])
                log_handshake(handshake_status)

        with logger.contextualize(
            request_id=uuid4().hex,
            method="WebSocket",
            target=_safe_page_path(scope.get("path")) or "/",
            client_addr=_client_addr(scope),
            http_version=scope.get("http_version", "1.1"),
        ):
            try:
                await self.app(scope, receive_with_lifecycle, send_with_lifecycle)
            except BaseException:
                failed = True
                raise
            finally:
                if handshake_status is None and not disconnected:
                    log_handshake(500)
                elif accepted or (handshake_status is None and disconnected):
                    # Connection lifetime is not request latency; don't apply HTTP slow thresholds.
                    level = (
                        "ERROR"
                        if failed
                        else "WARNING"
                        if not disconnected or close_code not in {1000, 1001, 1005, 1012}
                        else "INFO"
                    )
                    logger.bind(
                        event="websocket_disconnect",
                        phase="end",
                        request_kind="websocket",
                        accepted=accepted,
                        close_code=close_code,
                        completed=disconnected,
                        failed=failed,
                        duration_ms=round((perf_counter() - started) * 1000, 2),
                    ).log(level, "WebSocket closed (code={})", close_code)
