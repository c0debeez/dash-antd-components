"""Lazy registry for component documentation layouts."""

from __future__ import annotations

import ast
import re
from collections.abc import Iterator, Mapping
from functools import lru_cache
from importlib import import_module
from pathlib import Path

from ..config import MARKDOWN_PATH
from .spec import DemoSpec

DEMO_DIRECTIVE = re.compile(r"<!--\s*demo:([^>]+?)\s*-->")


def module_segment(value: str) -> str:
    return value.replace("-", "_")


@lru_cache(maxsize=1)
def demo_pages() -> dict[str, str]:
    """Map every Markdown demo directive to its owning page."""
    result: dict[str, str] = {}
    for path in MARKDOWN_PATH.glob("*/*.md"):
        page_key = path.stem
        for demo_id in DEMO_DIRECTIVE.findall(path.read_text(encoding="utf-8")):
            normalized = demo_id.strip()
            previous = result.setdefault(normalized, page_key)
            if previous != page_key:
                raise ValueError(f"Demo {normalized!r} is declared by both {previous!r} and {page_key!r}")
    layouts_root = Path(__file__).resolve().parent
    for path in layouts_root.glob("*/*/layout.py"):
        for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
            if not isinstance(node, ast.Call) or not isinstance(node.func, ast.Name) or node.func.id != "DemoSpec":
                continue
            if len(node.args) < 2 or not all(isinstance(arg, ast.Constant) for arg in node.args[:2]):
                continue
            demo_id_node, page_key_node = node.args[:2]
            if not isinstance(demo_id_node, ast.Constant) or not isinstance(page_key_node, ast.Constant):
                continue
            demo_id, page_key = str(demo_id_node.value), str(page_key_node.value)
            previous = result.setdefault(demo_id, page_key)
            if previous != page_key:
                raise ValueError(f"Demo {demo_id!r} belongs to both {previous!r} and {page_key!r}")
    return result


def page_module_names(page_key: str) -> tuple[str, ...]:
    from ..utils.catalog import PAGES_BY_KEY

    page = PAGES_BY_KEY[page_key]
    module_key = page.key
    while page.parent is not None:
        page = PAGES_BY_KEY[page.parent]
        module_key = page.key
    module_category = "extensions" if module_key == "pdf" else page.category
    module = f"{__package__}.{module_segment(module_category)}.{module_segment(module_key)}.layout"
    return (module,)


@lru_cache(maxsize=None)
def page_demos(page_key: str) -> tuple[DemoSpec, ...]:
    """Import and return one page's demos on first use."""
    demos: list[DemoSpec] = []
    for module_name in page_module_names(page_key):
        module = import_module(module_name)
        demos.extend(demo for demo in module.DEMOS if demo.page == page_key)
    return tuple(demos)


@lru_cache(maxsize=None)
def get_demo(demo_id: str) -> DemoSpec | None:
    page_key = demo_pages().get(demo_id)
    if page_key is None:
        return None
    return next((demo for demo in page_demos(page_key) if demo.id == demo_id), None)


class DemoRegistry(Mapping[str, DemoSpec]):
    """Mapping-compatible facade that keeps page layout modules lazy."""

    def __getitem__(self, key: str) -> DemoSpec:
        demo = get_demo(key)
        if demo is None:
            raise KeyError(key)
        return demo

    def __iter__(self) -> Iterator[str]:
        return iter(demo_pages())

    def __len__(self) -> int:
        return len(demo_pages())


DEMOS: Mapping[str, DemoSpec] = DemoRegistry()


def clear_layout_caches() -> None:
    """Clear lazy registry caches for tests and development tooling."""
    get_demo.cache_clear()
    page_demos.cache_clear()
    demo_pages.cache_clear()


__all__ = ["DEMOS", "clear_layout_caches", "demo_pages", "get_demo", "page_demos"]
