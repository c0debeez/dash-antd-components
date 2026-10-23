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
from starlette.datastructures import Headers
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from ..config import DOCS_ROOT, Settings

_sink_ids: list[int] = []
_configuration: tuple[str, Path | None, int, int, bool, bool, int] | None = None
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


def _console_record_visible(record, *, verbose: bool) -> bool:
    extra = record["extra"]
    if verbose or extra.get("event") != "http_request":
        return True
    return (
        extra.get("request_kind") not in {"asset", "poll"}
        or record["level"].no >= logging.WARNING
        or extra.get("slow", False)
        or extra.get("failed", False)
        or not extra.get("completed", True)
    )


def _create_sinks(settings: Settings, log_dir: Path | None, colorize: bool, enqueue: bool) -> list[int]:
    sink_ids = []
    verbose = settings.log_level in {"TRACE", "DEBUG"}
    try:
        sink_ids.append(
            logger.add(
                _write_stderr,
                level=settings.log_level,
                format=CONSOLE_FORMAT,
                filter=lambda record: _console_record_visible(record, verbose=verbose),
                enqueue=enqueue,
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
                    enqueue=enqueue,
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


def finish_logging(settings: Settings) -> None:
    """Release queue resources while keeping final server messages writable."""
    logger.complete()
    configure_logging(settings, enqueue=False)


def configure_logging(settings: Settings, *, enqueue: bool = True) -> None:
    """Install readable console output and optional per-process JSONL files."""
    global _configuration
    log_dir = (DOCS_ROOT / settings.log_dir.expanduser()).resolve() if settings.log_dir and not settings.testing else None
    colorize = sys.stderr.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"
    configuration = (
        settings.log_level,
        log_dir,
        settings.log_rotation_mb,
        settings.log_retention_days,
        colorize,
        enqueue,
        os.getpid(),
    )
    if _configuration != configuration:
        if log_dir is not None:
            log_dir.mkdir(parents=True, exist_ok=True, mode=0o750)
        sink_ids = _create_sinks(settings, log_dir, colorize, enqueue)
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

    def __init__(
        self,
        app: ASGIApp,
        access_log: bool = True,
        slow_request_ms: int = 1000,
        route_prefix: str = "/",
        page_paths: frozenset[str] = frozenset(),
    ) -> None:
        self.app = app
        self.access_log = access_log
        self.slow_request_ms = slow_request_ms
        self.route_prefix = f"/{route_prefix.strip('/')}".rstrip("/")
        self.page_paths = page_paths | {self.route_prefix or "/", f"{self.route_prefix}/"}

    def _request_target(self, scope: Scope) -> tuple[str, str, str]:
        route_path = getattr(scope.get("route"), "path", None)
        route = f"/{route_path.lstrip('/')}" if route_path else "<unmatched>"
        path = scope.get("path", "")
        relative = path.removeprefix(self.route_prefix) if self.route_prefix else path
        if relative.startswith(("/assets/", "/_dash-component-suites/", "/_dash-startup-loading/")):
            family = relative.split("/", 2)[1]
            return route, f"{self.route_prefix}/{family}/*", "asset"
        if relative in {"/_favicon.ico", "/favicon.ico"}:
            return route, f"{self.route_prefix}{relative}", "asset"
        if relative in {"/_reload-hash", "/_alive"}:
            return route, f"{self.route_prefix}{relative}", "poll"
        if path in self.page_paths:
            return route, path, "page"
        if relative == "/_dash-update-component":
            return route, route, "callback"
        # Never reveal arbitrary catch-all URLs or dynamic API path parameters.
        if route_path in {"{path:path}", "/{path:path}", f"{self.route_prefix}/{{path:path}}"}:
            return route, "<page>", "page"
        return route, route, "request"

    def _log_request(
        self, scope: Scope, request_id: str, started: float, status: int, completed: bool, failed: bool, streaming: bool
    ) -> None:
        route, target, kind = self._request_target(scope)
        elapsed_ms = (perf_counter() - started) * 1000
        slow = not streaming and elapsed_ms >= self.slow_request_ms
        level = "ERROR" if failed or status >= 500 else "WARNING" if status >= 400 or slow or not completed else "INFO"
        flags = []
        if slow:
            flags.append("slow")
        if failed:
            flags.append("failed")
        elif not completed:
            flags.append("incomplete")
        if flags or status >= 400:
            flags.append(f"request={request_id[:8]}")
        suffix = f" [{'; '.join(flags)}]" if flags else ""
        logger.bind(
            event="http_request",
            request_kind=kind,
            route=route,
            target=target,
            status=status,
            duration_ms=round(elapsed_ms, 2),
            completed=completed,
            failed=failed,
            slow=slow,
            streaming=streaming,
        ).log(level, "HTTP {:<7} {:<32} {:>3} {:>8.1f} ms{}", scope["method"], target, status, elapsed_ms, suffix)

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = uuid4().hex
        started = perf_counter()
        status = 500
        completed = False
        failed = False
        streaming = False

        async def send_with_request_id(message: Message) -> None:
            nonlocal status, completed, streaming
            if message["type"] == "http.response.start":
                status = message["status"]
                content_type = Headers(raw=message.get("headers", [])).get("content-type", "")
                streaming = content_type.partition(";")[0].strip().lower() == "text/event-stream"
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
                    self._log_request(scope, request_id, started, status, completed, failed, streaming)
                    # Unhandled exceptions propagate; the ASGI server owns their traceback.
