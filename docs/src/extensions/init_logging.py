"""Process-wide Loguru output and non-buffering HTTP request tracing."""

import inspect
import logging
import sys
from time import perf_counter
from uuid import uuid4

from loguru import logger
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from ..config import Settings

_sink_id: int | None = None
_configuration: tuple[str, str] | None = None
_FORMAT = (
    "{time:YYYY-MM-DD HH:mm:ss.SSS ZZ} | {level: <8} | {name}:{function}:{line} | {extra[request_id]} | {message}\n{exception}"
)


class InterceptHandler(logging.Handler):
    """Preserve standard-library severity, source and exception information."""

    def emit(self, record: logging.LogRecord) -> None:
        try:
            level = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        frame, depth = inspect.currentframe(), 0
        while frame:
            filename = frame.f_code.co_filename
            if depth > 0 and filename != logging.__file__ and not ("importlib" in filename and "_bootstrap" in filename):
                break
            frame = frame.f_back
            depth += 1
        logger.bind(stdlib_logger=record.name).opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def _format_record(record) -> str:
    record["extra"].setdefault("request_id", "-")
    return _FORMAT


def _write_stderr(message) -> None:
    # Resolve the stream at write time, including under test capture or reload.
    sys.stderr.write(message)


def configure_logging(settings: Settings) -> None:
    """Install one queued stderr sink per process; never create per-worker files."""
    global _sink_id, _configuration
    configuration = (settings.log_level, settings.log_format)
    if _configuration != configuration:
        if _sink_id is not None:
            logger.remove(_sink_id)
        elif _configuration is None:
            try:
                logger.remove(0)
            except ValueError:
                pass
        _sink_id = logger.add(
            _write_stderr,
            level=settings.log_level,
            format=_format_record,
            serialize=settings.log_format == "json",
            enqueue=True,
            backtrace=False,
            diagnose=False,
            colorize=False,
        )
        _configuration = configuration

    root = logging.getLogger()
    if not any(isinstance(handler, InterceptHandler) for handler in root.handlers):
        logging.basicConfig(handlers=[InterceptHandler()], level=logging.NOTSET, force=True)
    # Servers may install handlers before importing app:app. Route these once.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "gunicorn.error", "dash.dash", "socketio", "engineio"):
        standard_logger = logging.getLogger(name)
        standard_logger.handlers.clear()
        standard_logger.propagate = True
        standard_logger.disabled = False
        standard_logger.setLevel(logging.NOTSET)
    for name in ("uvicorn.access", "gunicorn.access"):
        logging.getLogger(name).disabled = True
    for name in ("httpx", "httpx2", "httpcore", "httpcore2", "openai"):
        logging.getLogger(name).setLevel(logging.WARNING)


class RequestLoggingMiddleware:
    """Trace HTTP requests without reading bodies or buffering streamed output."""

    def __init__(self, app: ASGIApp, access_log: bool = True) -> None:
        self.app = app
        self.access_log = access_log

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = uuid4().hex
        started = perf_counter()
        status = 500
        completed = False
        failed = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal status, completed
            if message["type"] == "http.response.start":
                status = message["status"]
                message = {
                    **message,
                    "headers": [(name, value) for name, value in message.get("headers", []) if name.lower() != b"x-request-id"]
                    + [(b"x-request-id", request_id.encode("ascii"))],
                }
            await send(message)
            if message["type"] == "http.response.body" and not message.get("more_body", False):
                completed = True

        with logger.contextualize(request_id=request_id, method=scope["method"]):
            try:
                await self.app(scope, receive, send_with_request_id)
            except BaseException:
                failed = True
                raise
            finally:
                if self.access_log:
                    # Route templates avoid logging URL parameters or unmatched user input.
                    route = getattr(scope.get("route"), "path", "<unmatched>")
                    duration_ms = round((perf_counter() - started) * 1000, 2)
                    level = "ERROR" if failed or status >= 500 else "WARNING" if status >= 400 else "INFO"
                    logger.bind(route=route, status=status, duration_ms=duration_ms, completed=completed, failed=failed).log(
                        level, "HTTP {} {} -> {} ({} ms, completed={})", scope["method"], route, status, duration_ms, completed
                    )
                    # Unhandled exceptions propagate; the ASGI server owns their traceback.
