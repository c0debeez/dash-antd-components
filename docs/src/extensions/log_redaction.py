"""Best-effort credential redaction for owned terminal and JSONL sinks."""

import re
import traceback

_SECRET_KEY = re.compile(
    r"(?i)^(?:authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|token|password|passwd|secret|client[_-]?secret)$"
)
_CREDENTIALS = re.compile(r"(?i)([a-z][a-z0-9+.-]{0,20}://)[^\s/@:]*:[^\s/@]+@")
_AUTH = re.compile(r"(?i)(?<![\w/.-])(Bearer|Basic)\s+[a-z0-9+/_=.~-]+")
_KEY_VALUE = re.compile(
    r"""(?i)(\b(?:authorization|api[_-]?key|access[_-]?token|refresh[_-]?token|token|password|passwd|secret|client[_-]?secret)\b["']?\s*[:=]\s*)(?:"[^"\n]*"|'[^'\n]*'|[^\s,;&)]+)"""
)
_API_TOKEN = re.compile(r"\bsk-[a-zA-Z0-9_-]{12,}\b")


def redact_text(value: str) -> str:
    value = _CREDENTIALS.sub(r"\1[REDACTED]@", value)
    value = _AUTH.sub(r"\1 [REDACTED]", value)
    value = _KEY_VALUE.sub(r"\1[REDACTED]", value)
    return _API_TOKEN.sub("[REDACTED]", value)


def _redact_extra(value, depth=0):
    if depth > 8:
        return "<depth-limit>"
    if isinstance(value, str):
        return redact_text(value)
    if isinstance(value, dict):
        return {
            key: "[REDACTED]" if isinstance(key, str) and _SECRET_KEY.fullmatch(key) else _redact_extra(item, depth + 1)
            for key, item in value.items()
        }
    if isinstance(value, (list, tuple)):
        return [_redact_extra(item, depth + 1) for item in value]
    if value is None or isinstance(value, (bool, int, float)):
        return value
    return redact_text(str(value))


def sanitize_record(record) -> None:
    record["message"] = redact_text(record["message"])
    record["extra"] = _redact_extra(record["extra"])
    error = record["exception"]
    if error:
        # Render and redact the entire chain, including source lines, without locals.
        if "safe_traceback" not in record:
            record["safe_traceback"] = redact_text("".join(traceback.format_exception(*error)))
        safe_message = redact_text(str(error.value))
        if safe_message != str(error.value):
            record["exception"] = error._replace(value=Exception(safe_message))
    else:
        record["safe_traceback"] = ""


def json_log_format(record) -> str:
    sanitize_record(record)
    # Dynamic formats do not append the unredacted built-in exception renderer.
    return "{message}\n{safe_traceback}"
