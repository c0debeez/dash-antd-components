"""Process-wide Loguru output and non-buffering HTTP request tracing."""

import inspect
import logging
import os
import sys
from datetime import timedelta
from pathlib import Path
from time import perf_counter
from uuid import uuid4

from loguru import logger
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from ..config import DOCS_ROOT, Settings

_sink_ids: list[int] = []
_configuration: tuple[str, Path | None, int, int, bool, int] | None = None
CONSOLE_FORMAT = "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{message}</cyan>"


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


def _write_stderr(message) -> None:
    # Resolve the stream at write time, including under test capture or reload.
    sys.stderr.write(message)


def _open_log_file(filename: str, flags: int) -> int:
    return os.open(filename, flags, 0o640)


def redirect_logger(standard_logger: logging.Logger) -> None:
    """Remove framework handlers while preserving their logging API and %-formatting."""
    standard_logger.handlers.clear()
    standard_logger.propagate = True
    standard_logger.disabled = False
    standard_logger.setLevel(logging.NOTSET)


def _create_sinks(settings: Settings, log_dir: Path | None, colorize: bool) -> list[int]:
    sink_ids = []
    try:
        sink_ids.append(
            logger.add(
                _write_stderr,
                level=settings.log_level,
                format=CONSOLE_FORMAT,
                enqueue=True,
                backtrace=False,
                diagnose=False,
                colorize=colorize,
            )
        )
        if log_dir is not None:
            # Independent writers must not rotate the same file in multi-worker deployments.
            sink_ids.append(
                logger.add(
                    log_dir / f"docs-{os.getpid()}.jsonl",
                    level=settings.log_level,
                    format="{message}",
                    serialize=True,
                    rotation=f"{settings.log_rotation_mb} MB",
                    retention=timedelta(days=settings.log_retention_days),
                    encoding="utf-8",
                    opener=_open_log_file,
                    enqueue=True,
                    backtrace=False,
                    diagnose=False,
                    colorize=False,
                )
            )
    except Exception:
        for sink_id in sink_ids:
            logger.remove(sink_id)
        raise
    return sink_ids


def _configure_standard_logging() -> None:
    root = logging.getLogger()
    if not any(isinstance(handler, InterceptHandler) for handler in root.handlers):
        logging.basicConfig(handlers=[InterceptHandler()], level=logging.NOTSET, force=True)
    # Servers may install handlers before importing app:app. Route these once.
    for name in ("uvicorn", "uvicorn.error", "uvicorn.access", "gunicorn.error", "dash.dash", "socketio", "engineio"):
        redirect_logger(logging.getLogger(name))
    for name in ("uvicorn.access", "gunicorn.access"):
        logging.getLogger(name).disabled = True
    for name in ("httpx", "httpx2", "httpcore", "httpcore2", "openai"):
        logging.getLogger(name).setLevel(logging.WARNING)


def configure_logging(settings: Settings) -> None:
    """Install readable console output and optional per-process JSONL files."""
    global _configuration
    log_dir = (DOCS_ROOT / settings.log_dir.expanduser()).resolve() if settings.log_dir and not settings.testing else None
    colorize = sys.stderr.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"
    configuration = (settings.log_level, log_dir, settings.log_rotation_mb, settings.log_retention_days, colorize, os.getpid())
    if _configuration != configuration:
        if log_dir is not None:
            log_dir.mkdir(parents=True, exist_ok=True, mode=0o750)
        sink_ids = _create_sinks(settings, log_dir, colorize)
        for sink_id in _sink_ids:
            logger.remove(sink_id)
        if _configuration is None:
            try:
                logger.remove(0)
            except ValueError:
                pass
        _sink_ids[:] = sink_ids
        _configuration = configuration
    _configure_standard_logging()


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
