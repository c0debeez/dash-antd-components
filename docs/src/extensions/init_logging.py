"""Process-wide Loguru output and non-buffering HTTP request tracing."""

import inspect
import json
import logging
import os
import sys
import zlib
from collections import Counter
from collections.abc import Mapping
from contextvars import ContextVar
from datetime import timedelta
from http import HTTPStatus
from pathlib import Path
from time import monotonic, perf_counter
from typing import Any
from urllib.parse import quote, unquote, urlsplit
from uuid import uuid4

from loguru import logger
from starlette.datastructures import Headers, State
from starlette.routing import BaseRoute, Match, Mount
from starlette.types import ASGIApp, Message, Receive, Scope, Send

from ..config import DOCS_ROOT, Settings
from .log_redaction import json_log_format, redact_text, sanitize_record

_sink_ids: list[int] = []
_configuration: tuple[Any, ...] | None = None
CALLBACK_BODY_LIMIT = 64 * 1024
_INTERNAL_REQUEST_KINDS = frozenset({"asset", "poll", "bootstrap", "callback"})
_request_details: ContextVar[dict[str, Any] | None] = ContextVar("request_log_details", default=None)


def _is_internal_request(kind: str, method: str) -> bool:
    return kind in _INTERNAL_REQUEST_KINDS or (kind == "mcp" and method == "GET")


def _console_format(record) -> str:
    sanitize_record(record)
    extra = record["extra"]
    message = record["message"]
    if extra.get("event") == "websocket_disconnect":
        request_line = json.dumps(f"WebSocket {extra['target']} HTTP/{extra.get('http_version', '1.1')}")
        code = extra.get("close_code")
        message = f"{extra.get('client_addr') or '-'} - {request_line} CLOSED"
        if code is not None:
            message += f" (code={code})"
        if extra.get("failed"):
            message += " [failed]"
    elif extra.get("event") in {"http_request", "http_stream_start", "page_navigation", "websocket_handshake"}:
        status = extra["status"]
        try:
            phrase = HTTPStatus(status).phrase
        except ValueError:
            phrase = ""
        request_line = json.dumps(f"{extra.get('method', '-')} {extra['target']} HTTP/{extra.get('http_version', '1.1')}")
        message = f"{extra.get('client_addr') or '-'} - {request_line} {status} {phrase}".rstrip()
    record["console_message"] = message
    record["console_level"] = f"{record['level'].name}:".ljust(9)
    color = {"DEBUG": "cyan", "INFO": "green", "WARNING": "yellow", "ERROR": "red", "CRITICAL": "red"}.get(
        record["level"].name, "white"
    )
    return f"<{color}>{{console_level}}</{color}> {{console_message}}\n{{safe_traceback}}"


def mark_callback_error(error: Exception) -> dict[str, Any]:
    """Keep handled Dash failures distinguishable from successful HTTP 200 replies."""
    details = _request_details.get()
    if details is not None:
        details["callback_error"] = type(error).__name__
    return details or {}


def log_page_navigation(status: int = 200) -> None:
    """Defer a logical page result until its real HTTP response has completed."""
    details = _request_details.get()
    if details is not None and details.get("page_path") and details.get("page_source") in {"route", "location"}:
        details["navigation_status"] = status


def _log_label(value: str, limit: int = 160) -> str:
    clean = "".join(char if char.isprintable() else " " for char in value)
    return clean if len(clean) <= limit else clean[: limit - 3] + "..."


def _safe_page_path(value: Any) -> str | None:
    if not isinstance(value, str) or not value.startswith("/") or value.startswith("//"):
        return None
    try:
        parsed = urlsplit(value)
    except ValueError:
        return None
    if parsed.scheme or parsed.netloc:
        return None
    path = quote(redact_text(unquote(parsed.path)), safe="/-._~")
    return path if len(path) <= 2048 else path[:2045] + "..."


def _decode_callback_body(body: bytes | bytearray, encoding: str) -> bytes | bytearray:
    """Bound decompression independently of the compressed request's size."""
    if encoding == "gzip":
        try:
            decoder = zlib.decompressobj(zlib.MAX_WBITS | 16)
            body = decoder.decompress(body, CALLBACK_BODY_LIMIT + 1)
        except zlib.error as error:
            raise ValueError("invalid-compression") from error
        if len(body) > CALLBACK_BODY_LIMIT:
            raise ValueError("body-limit")
        if not decoder.eof or decoder.unused_data:
            raise ValueError("invalid-compression")
    elif encoding not in {"", "identity"}:
        raise ValueError("unsupported-encoding")
    return body


def _dependency_label(component_id: str | dict, prop: str) -> str:
    if not isinstance(component_id, dict):
        return _log_label(f"{component_id}.{prop}")
    name = component_id.get("type", "pattern")
    fields = []
    for key, value in sorted(component_id.items()):
        if key == "type":
            continue
        label = value[0] if isinstance(value, list) and len(value) == 1 else value
        fields.append(f"{key}={label}")
    suffix = f"[{', '.join(fields)}]" if fields else ""
    return _log_label(f"{name}{suffix}.{prop}")


def _registered_input(item: dict):
    # Import Dash only in workers handling callbacks, not in the reload supervisor.
    from dash import ALL, ALLSMALLER, MATCH, Input

    component_id = item["id"]
    if component_id.startswith("{"):
        component_id = json.loads(component_id)
    label = _dependency_label(component_id, item["property"])
    if isinstance(component_id, dict):
        wildcards = {"ALL": ALL, "MATCH": MATCH, "ALLSMALLER": ALLSMALLER}
        component_id = {
            key: wildcards[value[0]] if isinstance(value, list) and len(value) == 1 and value[0] in wildcards else value
            for key, value in component_id.items()
        }
    return Input(component_id, item["property"], partial_pattern=item.get("partial", False)), label


def _callback_triggers(changed: list[str], inputs: list[dict]) -> dict[str, Any]:
    from dash import Input

    registered = [_registered_input(item) for item in inputs]
    counts: dict[str, int] = {}
    for trigger in changed:
        label = "<unrecognized>"
        component_id, _, prop = trigger.rpartition(".")
        try:
            concrete_id = json.loads(component_id) if component_id.startswith("{") else component_id
            concrete = Input(concrete_id, prop)
            label = next((name for dependency, name in registered if dependency == concrete), label)
        except (ValueError, TypeError, RecursionError):
            pass
        counts[label] = counts.get(label, 0) + 1
    return {
        "triggered": list(counts)[:16],
        "trigger_counts": dict(list(counts.items())[:16]),
        "trigger_group_count": len(counts),
    }


def _callback_identity(callback: Mapping[str, Any], output: str) -> dict[str, Any]:
    registered = callback.get("output")
    outputs = registered if isinstance(registered, list) else [registered] if registered is not None else []
    labels = [_dependency_label(item.component_id, item.component_property) for item in outputs]
    function = callback.get("callback")
    name = None
    if function is not None:
        try:
            function = inspect.unwrap(function)
        except ValueError:
            pass
        module = getattr(function, "__module__", "").removeprefix("src.callbacks.")
        qualname = getattr(function, "__qualname__", type(function).__name__).split("<locals>.")[-1]
        name = _log_label(f"{module}.{qualname}".lstrip("."), 256)
    identity: dict[str, Any] = {"outputs": labels or [_log_label(output, 2048)], "output_count": len(outputs) or 1}
    # Docgen reserves literal {"function": ...} dictionaries for FunctionProps.
    identity["function"] = name
    return identity


def _callback_summary(details: dict[str, Any]) -> tuple[str, str]:
    outputs = details["outputs"]
    count = details["output_count"]
    if count > 1:
        target = f"{_log_label(details.get('function') or outputs[0], 76)} [out={count}]"
    else:
        target = outputs[0]
    triggers = details["trigger_counts"]
    trigger = (
        "initial"
        if details["initial"]
        else ", ".join(f"{name} x{count}" if count > 1 else name for name, count in list(triggers.items())[:3])
    )
    if details["trigger_group_count"] > 3:
        trigger += f" (+{details['trigger_group_count'] - 3} groups)"
    return _log_label(target, 96), _log_label(trigger, 128)


def _request_description(kind: str, target: str, details: dict[str, Any]) -> tuple[str, str, str]:
    if kind != "callback":
        return kind, target, ""
    if details.get("transport"):
        return "stream", f"Dash {details['transport']}", ""
    if details.get("output"):
        target, trigger = _callback_summary(details)
        suffix = f" <- {trigger}"
    else:
        suffix = f" [metadata={details.get('metadata', 'unavailable')}]"
    if details.get("page_path"):
        target = f"page={details['page_path']} | cb={target}"
    return kind, target, suffix


def _callback_page(payload: dict, callback: Mapping[str, Any], pages: frozenset[str], prefix: str) -> dict[str, Any]:
    declared = {(item["id"], item["property"]) for item in callback.get("inputs", []) + callback.get("state", [])}
    for field in ("inputs", "state"):
        items = payload.get(field, [])
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict) or not isinstance(item.get("id"), str) or not isinstance(item.get("property"), str):
                continue
            identity = (item["id"], item["property"])
            if identity in declared and identity in {("location", "pathname"), ("route", "data")}:
                context = _page_value(identity, item.get("value"), pages, prefix)
                if context:
                    return context
    return {}


def _page_value(identity: tuple[str, str], value: Any, pages: frozenset[str], prefix: str) -> dict[str, Any]:
    path = None
    if identity == ("location", "pathname"):
        path = value
    elif isinstance(value, dict):
        kind, key = value.get("kind"), value.get("key")
        if not isinstance(kind, str):
            return {}
        if kind == "overview":
            path = prefix or "/"
        elif kind == "openapi":
            path = f"{prefix}/docs"
        elif kind in {"component", "example"} and isinstance(key, str):
            path = f"{prefix}/{'components' if kind == 'component' else 'examples'}/{key}"
        elif kind == "not-found":
            path = _safe_page_path(value.get("pathname") or value.get("initial_path"))
            return {
                "page_path": path or "<not-found>",
                "page_source": identity[0],
                "initial_document": path is not None and _safe_page_path(value.get("initial_path")) == path,
            }
    if isinstance(path, str):
        path = path.rstrip("/") or "/"
        if path in pages:
            return {
                "page_path": path,
                "page_source": identity[0],
                "initial_document": isinstance(value, dict) and value.get("initial_path") == path,
            }
    return {}


def _callback_metadata(
    body: bytes | bytearray,
    callbacks: Mapping[str, Any],
    encoding: str = "",
    pages: frozenset[str] = frozenset(),
    prefix: str = "",
) -> dict[str, Any]:
    """Retain registered identifiers and allowlisted page context, not arbitrary values."""
    try:
        body = _decode_callback_body(body, encoding)
    except ValueError as error:
        return {"metadata": str(error)}
    try:
        payload = json.loads(body)
    except (ValueError, RecursionError):
        return {"metadata": "invalid-json"}
    if not isinstance(payload, dict):
        return {"metadata": "invalid-envelope"}
    for key, transport in (("streamDownlink", "downlink"), ("streamCancel", "cancel")):
        if payload.get(key) is not None:
            return {"metadata": "available", "transport": transport}
    if not isinstance(output := payload.get("output"), str):
        return {"metadata": "invalid-envelope"}
    if output not in callbacks:
        return {"metadata": "unregistered-callback"}
    callback = callbacks[output]
    changed = payload.get("changedPropIds", [])
    if not isinstance(changed, list) or not all(isinstance(item, str) for item in changed):
        return {"metadata": "invalid-triggers"}
    return {
        "metadata": "available",
        "output": _log_label(output, 2048),
        **_callback_identity(callback, output),
        **_callback_triggers(changed, callback.get("inputs", [])),
        **_callback_page(payload, callback, pages, prefix),
        "initial": not changed,
        "trigger_count": len(changed),
        "background": bool(callback.get("background")),
    }


def _callback_receive(
    receive: Receive,
    callbacks: Mapping[str, Any],
    details: dict[str, Any],
    encoding: str,
    pages: frozenset[str],
    prefix: str,
) -> Receive:
    body = bytearray()
    capture = True

    async def receive_with_metadata() -> Message:
        nonlocal capture
        message = await receive()
        if capture and message["type"] == "http.request":
            chunk = message.get("body", b"")
            if len(body) + len(chunk) > CALLBACK_BODY_LIMIT:
                body.clear()
                details["metadata"] = "body-limit"
                capture = False
            else:
                body.extend(chunk)
                if not message.get("more_body", False):
                    details.update(_callback_metadata(body, callbacks, encoding, pages, prefix))
                    body.clear()
                    capture = False
        return message

    return receive_with_metadata


class InterceptHandler(logging.Handler):
    """Preserve standard-library severity, source and exception information."""

    def emit(self, record: logging.LogRecord) -> None:
        if (
            record.name == "uvicorn.error"
            and record.levelno == logging.INFO
            and isinstance(record.msg, str)
            and (
                record.msg in {"connection open", "connection closed", "connection rejected (%d %s)"}
                or record.msg.startswith('%s - "WebSocket %s" ')
            )
        ):
            # ASGI lifecycle records replace Uvicorn's query-bearing, duplicate lines.
            return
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
    sys.stderr.write(redact_text(str(message)))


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
    if not verbose and extra.get("event") == "websocket_disconnect" and record["level"].no < logging.WARNING:
        return False
    if (
        not verbose
        and extra.get("event") == "http_request"
        and extra.get("streaming")
        and extra.get("completed")
        and not extra.get("failed")
        and not extra.get("callback_failed")
        and record["level"].no < logging.WARNING
    ):
        # Stream headers already emitted the access line; keep final metrics in JSON.
        return False
    if not verbose and extra.get("event") == "page_navigation" and extra.get("console_duplicate"):
        return False
    if verbose or extra.get("event") not in {"http_request", "http_stream_start"}:
        return True
    return (
        (
            not extra.get("internal_request", extra.get("request_kind") in _INTERNAL_REQUEST_KINDS)
            and extra.get("dash_callback", {}).get("metadata") in {None, "available"}
        )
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
                format=_console_format,
                filter=lambda record: _console_record_visible(record, verbose=verbose),
                enqueue=enqueue,
                backtrace=False,
                diagnose=False,
                colorize=colorize,
            )
        )
        if log_dir is not None:
            # Independent writers must not rotate the same file in multi-worker deployments.
            channels = ("access", "app", "error") if settings.log_split_files else (None,)
            for channel in channels:
                filename = f"docs-{channel}-{os.getpid()}.jsonl" if channel else f"docs-{os.getpid()}.jsonl"
                sink_ids.append(
                    logger.add(
                        log_dir / filename,
                        level=settings.log_level,
                        format=json_log_format,
                        filter=lambda record, channel=channel: channel is None or _file_channel(record) == channel,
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


def _file_channel(record) -> str:
    if record["level"].no >= logging.ERROR:
        return "error"
    return (
        "access"
        if record["extra"].get("event")
        in {"http_request", "http_stream_start", "page_navigation", "websocket_handshake", "websocket_disconnect"}
        else "app"
    )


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
    # Loguru's multiprocessing queue needs POSIX semaphores unavailable on Vercel/Lambda.
    enqueue = enqueue and os.environ.get("VERCEL") != "1" and not os.environ.get("AWS_LAMBDA_FUNCTION_NAME")
    log_dir = (DOCS_ROOT / settings.log_dir.expanduser()).resolve() if settings.log_dir and not settings.testing else None
    colorize = sys.stderr.isatty() and "NO_COLOR" not in os.environ and os.environ.get("TERM") != "dumb"
    configuration = (
        settings.log_level,
        log_dir,
        settings.log_rotation_mb,
        settings.log_retention_days,
        settings.log_split_files,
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
    """Trace HTTP and bounded Dash metadata without consuming bodies or buffering output."""

    def __init__(
        self,
        app: ASGIApp,
        access_log: bool = True,
        slow_request_ms: int = 1000,
        route_prefix: str = "/",
        page_paths: frozenset[str] = frozenset(),
        callbacks: Mapping[str, Any] | None = None,
        slow_thresholds: Mapping[str, int] | None = None,
        metadata_summary_seconds: int = 60,
        owner_state: State | None = None,
        routes: list[BaseRoute] | None = None,
    ) -> None:
        self.app = app
        self.access_log = access_log
        self.slow_request_ms = slow_request_ms
        self.route_prefix = f"/{route_prefix.strip('/')}".rstrip("/")
        self.page_paths = page_paths | {self.route_prefix or "/", f"{self.route_prefix}/"}
        self.callbacks = callbacks if callbacks is not None else {}
        self.routes = routes if routes is not None else []
        self.slow_thresholds = slow_thresholds or {}
        self.metadata_summary_seconds = metadata_summary_seconds
        self._metadata_counts: Counter[str] = Counter()
        self._metadata_reported_at = monotonic()
        if owner_state is not None:
            owner_state.request_logging = self

    def flush_metadata_summary(self, *, force: bool = True) -> None:
        now = monotonic()
        if not force and now - self._metadata_reported_at < self.metadata_summary_seconds:
            return
        counts = dict(self._metadata_counts)
        self._metadata_counts.clear()
        self._metadata_reported_at = now
        if counts:
            logger.bind(event="callback_metadata_summary", request_id=None, dash_callback={}, counts=counts).warning(
                "Dash callback metadata unavailable: {}", ", ".join(f"{key}={value}" for key, value in sorted(counts.items()))
            )

    def _slow_policy(self, scope: Scope, kind: str, details: dict[str, Any]) -> tuple[str, int]:
        if kind == "callback" and details.get("function") == "app.routing.render_route":
            kind = "page"
        elif scope.get("path", "").startswith(f"{self.route_prefix}/api/"):
            kind = "api"
        return kind, self.slow_thresholds.get(kind, self.slow_request_ms)

    def _count_metadata(self, details: dict[str, Any]) -> None:
        reason = details.get("metadata")
        if reason and reason != "available":
            self._metadata_counts[reason] += 1
        self.flush_metadata_summary(force=False)

    def _referrer_page(self, scope: Scope) -> dict[str, str]:
        headers = Headers(raw=scope.get("headers", []))
        try:
            referrer = urlsplit(headers.get("referer", ""))
            if (
                referrer.scheme not in {"http", "https"}
                or referrer.scheme != scope.get("scheme", "http")
                or referrer.netloc.lower() != headers.get("host", "").lower()
            ):
                return {}
        except ValueError:
            return {}
        path = referrer.path.rstrip("/") or "/"
        return {"page_path": path, "page_source": "referer"} if path in self.page_paths else {}

    def _request_target(self, scope: Scope) -> tuple[str, str, str]:
        route_path = scope.get("docs.log_route") or getattr(scope.get("route"), "path", None)
        route = f"/{route_path.lstrip('/')}" if route_path else "<unmatched>"
        path = scope.get("path", "")
        relative = path.removeprefix(self.route_prefix) if self.route_prefix else path
        if relative.startswith(("/assets/", "/_dash-component-suites/", "/_dash-splash-plugin/")):
            family = relative.split("/", 2)[1]
            return route, f"{self.route_prefix}/{family}/*", "asset"
        if relative in {"/_favicon.ico", "/favicon.ico"}:
            return route, f"{self.route_prefix}{relative}", "asset"
        if relative in {"/_reload-hash", "/_alive"}:
            return route, f"{self.route_prefix}{relative}", "poll"
        if path in self.page_paths:
            return route, path, "page"
        if relative == "/_dash-update-component":
            return route, f"{self.route_prefix}{relative}", "callback"
        if relative in {"/_dash-layout", "/_dash-dependencies"}:
            return route, f"{self.route_prefix}{relative}", "bootstrap"
        if relative.startswith("/_dash-devtools-plus/"):
            return route, route, "poll"
        if relative == "/_mcp":
            return route, f"{self.route_prefix}/_mcp", "mcp"
        # Show unknown document paths, but keep dynamic business API parameters masked.
        if route_path in {"{path:path}", "/{path:path}", f"{self.route_prefix}/{{path:path}}"}:
            return route, _safe_page_path(path) or "<page>", "page"
        return route, route, "request"

    def _resolve_route(self, scope: Scope, routing_scope: Scope) -> None:
        """Fill gaps left by Starlette Route/Mount without exposing path parameters."""
        if (
            not self.access_log
            or scope.get("docs.log_route") is not None
            or getattr(scope.get("route"), "path", None) is not None
        ):
            return
        partial = None
        # Use the entry scope: Mount changes root_path while serving static files.
        # Keep the live route list so endpoints registered after app creation work.
        for route in self.routes:
            match, _ = route.matches(routing_scope)
            if match == Match.FULL:
                partial = route
                break
            if match == Match.PARTIAL and partial is None:
                partial = route
        path = getattr(partial, "path", None)
        if path is not None:
            scope["docs.log_route"] = f"{path}/{{path:path}}" if isinstance(partial, Mount) else path

    def _log_request(
        self,
        scope: Scope,
        request_id: str,
        started: float,
        status: int,
        completed: bool,
        failed: bool,
        streaming: bool,
        details: dict[str, Any],
        response_bytes: int,
    ) -> None:
        route, target, kind = self._request_target(scope)
        internal_request = _is_internal_request(kind, scope["method"])
        elapsed_ms = (perf_counter() - started) * 1000
        slow_kind, slow_threshold = self._slow_policy(scope, kind, details)
        slow = not streaming and elapsed_ms >= slow_threshold
        callback_error = bool(details.get("callback_error"))
        level = (
            "ERROR"
            if failed or callback_error or status >= 500
            else "WARNING"
            if status >= 400 or slow or not completed
            else "INFO"
        )
        flags = []
        if slow:
            flags.append("slow")
        if failed:
            flags.append("failed")
        elif not completed:
            flags.append("incomplete")
        if callback_error:
            flags.append("callback-error")
        if kind == "callback" and status == 204:
            flags.append("no-update")
        if streaming:
            flags.append("stream")
        suffix = f" [{'; '.join(flags)}]" if flags else ""
        kind, display_target, description = _request_description(kind, target, details)
        if streaming:
            kind, display_target = "stream", f"CLOSE {display_target}"
        suffix += description
        page_path = details.get("page_path")
        document_path = target if kind == "page" and target.startswith("/") else None
        logger.bind(
            event="http_request",
            logical_request=False,
            internal_request=internal_request,
            client_addr=_client_addr(scope),
            http_version=scope.get("http_version", "1.1"),
            phase="end",
            request_kind=kind,
            route=route,
            target=target,
            status=status,
            duration_ms=round(elapsed_ms, 2),
            completed=completed,
            failed=failed,
            slow=slow,
            slow_kind=slow_kind,
            slow_threshold_ms=slow_threshold,
            streaming=streaming,
            callback_failed=callback_error,
            response_bytes=response_bytes,
            page_path=document_path or page_path,
            page_source="request" if document_path else details.get("page_source"),
        ).log(
            level,
            "HTTP {:<7} {:>3} {:>8.1f} ms | {:<8} | request={} | {}{}",
            scope["method"],
            status,
            elapsed_ms,
            "init" if kind == "bootstrap" else kind,
            request_id[:8],
            display_target,
            suffix,
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return
        request_id = uuid4().hex
        routing_scope = dict(scope)
        started = perf_counter()
        status = 500
        completed = False
        failed = False
        streaming = False
        response_bytes = 0
        details: dict[str, Any] = {}
        if (
            self.access_log
            and scope.get("method") == "POST"
            and scope.get("path") == f"{self.route_prefix}/_dash-update-component"
        ):
            details.update(self._referrer_page(scope))
            encoding = Headers(raw=scope.get("headers", [])).get("content-encoding", "").strip().lower()
            receive = _callback_receive(receive, self.callbacks, details, encoding, self.page_paths, self.route_prefix)

        async def send_with_request_id(message: Message) -> None:
            nonlocal status, completed, streaming, response_bytes
            if message["type"] == "http.response.start":
                status = message["status"]
                self._resolve_route(scope, routing_scope)
                content_type = Headers(raw=message.get("headers", [])).get("content-type", "")
                streaming = content_type.partition(";")[0].strip().lower() in {"text/event-stream", "application/x-ndjson"}
                message = {
                    **message,
                    "headers": [(name, value) for name, value in message.get("headers", []) if name.lower() != b"x-request-id"]
                    + [(b"x-request-id", request_id.encode("ascii"))],
                }
            await send(message)
            if message["type"] == "http.response.start" and streaming and self.access_log:
                self._log_stream_start(scope, request_id, started, status, details)
            if message["type"] == "http.response.body":
                response_bytes += len(message.get("body", b""))
            if message["type"] == "http.response.body" and not message.get("more_body", False):
                completed = True

        token = _request_details.set(details)
        with logger.contextualize(
            request_id=request_id,
            method=scope["method"],
            dash_callback=details,
            client_addr=_client_addr(scope),
            http_version=scope.get("http_version", "1.1"),
        ):
            try:
                await self.app(scope, receive, send_with_request_id)
            except BaseException:
                failed = True
                raise
            finally:
                try:
                    if self.access_log:
                        self._resolve_route(scope, routing_scope)
                        self._count_metadata(details)
                        self._log_page_result(scope, status, completed, details)
                        self._log_request(
                            scope, request_id, started, status, completed, failed, streaming, details, response_bytes
                        )
                finally:
                    _request_details.reset(token)
                    # Unhandled exceptions propagate; the ASGI server owns their traceback.

    def _log_page_result(self, scope: Scope, transport_status: int, completed: bool, details: dict[str, Any]) -> None:
        status = details.get("navigation_status")
        if status is None or (not completed and status < 400):
            return
        _, transport_target, _ = self._request_target(scope)
        path = details["page_path"]
        level = "ERROR" if status >= 500 else "WARNING" if status >= 400 else "INFO"
        logger.bind(
            event="page_navigation",
            logical_request=True,
            method="GET",
            target=path,
            page_path=path,
            status=status,
            transport_method=scope["method"],
            transport_target=transport_target,
            transport_status=transport_status,
            console_duplicate=details.get("initial_document", False)
            and status == (200 if path.rstrip("/") in self.page_paths or path == "/" else 404),
        ).log(level, "Logical GET {} -> {}", path, status)

    def _log_stream_start(self, scope: Scope, request_id: str, started: float, status: int, details: dict[str, Any]) -> None:
        route, target, kind = self._request_target(scope)
        elapsed_ms = (perf_counter() - started) * 1000
        slow_kind, threshold = self._slow_policy(scope, kind, details)
        level = "ERROR" if status >= 500 else "WARNING" if status >= 400 or elapsed_ms >= threshold else "INFO"
        logger.bind(
            event="http_stream_start",
            internal_request=_is_internal_request(kind, scope["method"]),
            client_addr=_client_addr(scope),
            http_version=scope.get("http_version", "1.1"),
            phase="start",
            request_kind="stream",
            route=route,
            target=target,
            status=status,
            first_response_ms=round(elapsed_ms, 2),
            slow_kind=slow_kind,
            slow_threshold_ms=threshold,
            slow=elapsed_ms >= threshold,
            streaming=True,
            page_path=details.get("page_path"),
        ).log(
            level,
            "HTTP {:<7} {:>3} {:>8.1f} ms | stream   | request={} | OPEN {}",
            scope["method"],
            status,
            elapsed_ms,
            request_id[:8],
            target,
        )


def _client_addr(scope: Scope) -> str:
    client = scope.get("client")
    return _log_label(f"{client[0]}:{client[1]}", 128) if client else ""
