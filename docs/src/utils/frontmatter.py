"""Typed Markdown frontmatter used as the documentation page manifest."""

from __future__ import annotations

import re
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path
from typing import cast, get_args

from dash_antd_components.Icon import IconName

from ..config import MARKDOWN_PATH

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
REQUIRED_FIELDS = {"key", "title", "category", "order", "icon", "components"}
ALLOWED_FIELDS = REQUIRED_FIELDS | {"subgroup", "parent", "package"}
ICON_NAMES = frozenset(get_args(IconName))


@dataclass(frozen=True)
class PageSpec:
    key: str
    title: str
    category: str
    order: int
    icon: IconName
    components: tuple[str, ...]
    subgroup: str | None = None
    parent: str | None = None
    package: str = "dash-antd-components"


@dataclass(frozen=True)
class DocumentSource:
    page: PageSpec
    markdown: str


def _parse_list(value: str) -> tuple[str, ...]:
    if not (value.startswith("[") and value.endswith("]")):
        raise ValueError(f"Expected a bracketed list, received {value!r}")
    return tuple(item.strip() for item in value[1:-1].split(",") if item.strip())


def parse_document(path: Path) -> DocumentSource:
    source = path.read_text(encoding="utf-8")
    match = FRONTMATTER.match(source)
    if not match:
        raise ValueError(f"Missing frontmatter in {path}")

    values: dict[str, str] = {}
    for line in match.group(1).splitlines():
        name, separator, raw_value = line.partition(":")
        if not separator:
            raise ValueError(f"Invalid frontmatter line in {path}: {line}")
        key = name.strip()
        if key in values:
            raise ValueError(f"Duplicate frontmatter field {key!r} in {path}")
        values[key] = raw_value.strip()

    missing = REQUIRED_FIELDS - values.keys()
    unknown = values.keys() - ALLOWED_FIELDS
    if missing or unknown:
        raise ValueError(f"Invalid frontmatter fields in {path}: missing={sorted(missing)}, unknown={sorted(unknown)}")

    icon = values["icon"]
    if icon not in ICON_NAMES:
        raise ValueError(f"Unknown icon {icon!r} in {path}")
    components = _parse_list(values["components"])
    page = PageSpec(
        key=values["key"],
        title=values["title"],
        category=values["category"],
        order=int(values["order"]),
        icon=cast(IconName, icon),
        components=components,
        subgroup=values.get("subgroup") or None,
        parent=values.get("parent") or None,
        package=values.get("package") or "dash-antd-components",
    )
    if page.key != path.stem or page.category != path.parent.name:
        raise ValueError(f"Frontmatter path mismatch in {path}: {page.category}/{page.key}")
    return DocumentSource(page=page, markdown=source[match.end() :])


def _validate_page_hierarchy(result: dict[str, DocumentSource]) -> None:
    for key, document in result.items():
        parent = document.page.parent
        if parent is None:
            continue
        if parent == key or parent not in result:
            raise ValueError(f"Invalid parent {parent!r} for documentation page {key!r}")
        parent_page = result[parent].page
        if parent_page.category != document.page.category:
            raise ValueError(f"Documentation page {key!r} and parent {parent!r} must share a category")
        if document.page.components:
            raise ValueError(f"Child documentation page {key!r} cannot own generated components")
        ancestors = {key}
        cursor = parent
        while cursor is not None:
            if cursor in ancestors:
                raise ValueError(f"Cyclic documentation hierarchy at {key!r}")
            ancestors.add(cursor)
            cursor = result[cursor].page.parent
    empty_roots = [
        key
        for key, document in result.items()
        if not document.page.components and document.page.parent is None and document.page.package == "dash-antd-components"
    ]
    if empty_roots:
        raise ValueError(f"Root documentation pages must own at least one component: {empty_roots}")


@lru_cache(maxsize=1)
def document_sources() -> dict[str, DocumentSource]:
    result: dict[str, DocumentSource] = {}
    component_pages: dict[str, str] = {}
    for path in sorted(MARKDOWN_PATH.glob("*/*.md")):
        document = parse_document(path)
        if document.page.key in result:
            raise ValueError(f"Duplicate documentation page key: {document.page.key}")
        for component in document.page.components:
            previous = component_pages.setdefault(component, document.page.key)
            if previous != document.page.key:
                raise ValueError(f"Component {component!r} belongs to both {previous!r} and {document.page.key!r}")
        result[document.page.key] = document
    _validate_page_hierarchy(result)
    return result


def clear_frontmatter_cache() -> None:
    document_sources.cache_clear()


__all__ = ["DocumentSource", "PageSpec", "clear_frontmatter_cache", "document_sources", "parse_document"]
