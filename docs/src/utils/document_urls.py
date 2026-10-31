"""Stable language URLs shared by HTTP routing and documentation metadata."""

LOCALES = ("zh-cn", "en-us")
DEFAULT_SITE_URL = "https://www.dash-antd-components.com"


def split_document_path(path: str, prefix: str = "") -> tuple[str | None, str]:
    prefix = prefix.rstrip("/")
    if prefix and path != prefix and not path.startswith(prefix + "/"):
        return None, path
    relative = path[len(prefix) :] or "/"
    first, _, rest = relative.lstrip("/").partition("/")
    if first in LOCALES:
        return first, "/" + rest
    return None, relative


def localized_document_path(path: str, locale: str, prefix: str = "") -> str:
    _, relative = split_document_path(path, prefix)
    suffix = relative.rstrip("/")
    return f"{prefix.rstrip('/')}/{locale}{suffix or '/'}"
