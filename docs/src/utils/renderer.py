"""Load Markdown pages and inject executable Dash documentation blocks."""

from __future__ import annotations

import json
import re
from functools import lru_cache

import orjson
from dash import html
from dash.development.base_component import Component
from plotly.utils import PlotlyJSONEncoder

import dash_antd_components as dac

from ..config import API_PATH
from ..layouts.registry import DEMOS
from .catalog import CATEGORY_TITLES, PAGES_BY_KEY
from .frontmatter import document_sources
from .i18n import category_title, component_api_description, demo_text, document_text, page_title, text, translate

DIRECTIVE = re.compile(r"<!--\s*(demo|api|section):([^>]+?)\s*-->|<!--\s*empty-demo\s*-->")
I18N_BLOCK = re.compile(
    r"<!--\s*i18n:([^>]+?)\s*-->[ \t]*\n.*?"
    r"(?=\n(?:<!--\s*(?:i18n:|demo:|api:|section:|empty-demo\b)|##\s+API\b)|\Z)",
    re.DOTALL,
)

DOCUMENT_ANCHORS = {
    "l7": {
        "zh-cn": [
            ("container", "容器"),
            ("base-layers", "基础图层"),
            ("composite-layers", "复合图层"),
            ("controls", "控件组件"),
            ("legends", "图例组件"),
            ("analysis", "分析组件"),
            ("draw", "绘制组件"),
            ("api", "API"),
        ],
        "en-us": [
            ("container", "Container"),
            ("base-layers", "Base layers"),
            ("composite-layers", "Composite layers"),
            ("controls", "Controls"),
            ("legends", "Legends"),
            ("analysis", "Analysis"),
            ("draw", "Drawing"),
            ("api", "API"),
        ],
    }
}


@lru_cache(maxsize=1)
def api_index():
    return json.loads(API_PATH.read_text(encoding="utf-8"))["components"]


@lru_cache(maxsize=None)
def load_document(key: str):
    document = document_sources()[key]
    return document.page, document.markdown


def localize_markdown(markdown: str, locale="zh-cn") -> str:
    """Resolve localized Markdown blocks from the compiled gettext catalog."""
    return I18N_BLOCK.sub(
        lambda match: document_text(match.group(1).strip(), locale),
        markdown,
    )


def demo_card(demo, get_relative_path, locale="zh-cn", standalone=False):
    title, description = demo_text(demo, locale)
    menu_items = [
        {
            "key": "code",
            "icon": dac.Icon(icon="code-outlined"),
            "label": text("view_code", locale),
        }
    ]
    if not standalone:
        menu_items.insert(
            0,
            {
                "key": "open",
                "icon": dac.Icon(icon="export-outlined"),
                "label": text("open_demo", locale),
                "href": get_relative_path(f"/examples/{demo.id}"),
                "target": "_blank",
            },
        )
    card = html.Section(
        [
            html.Div(
                [
                    html.Div(
                        [
                            dac.Title(title, level=4, className="m-0"),
                            dac.Text(description, type="secondary"),
                        ],
                        className="min-w-0",
                    ),
                    dac.Dropdown(
                        dac.Button(icon=dac.Icon(icon="more-outlined"), type="text", shape="circle"),
                        id={"type": "usage-demo-more", "index": demo.id},
                        menu={
                            "selectable": True,
                            "items": menu_items,
                        },
                        trigger=["click"],
                        placement="bottomRight",
                    ),
                ],
                className="mb-5 flex items-start justify-between gap-4",
            ),
            dac.AlertErrorBoundary(
                demo.layout_for(locale),
                title=translate("content.页面加载失败", locale),
            ),
        ],
        id=demo.id,
        className=(
            "scroll-mt-24 rounded-lg border border-solid border-slate-200 bg-white p-6 shadow-sm "
            "dark:border-[var(--ant-color-border-secondary)] "
            "dark:bg-[var(--ant-color-bg-container)]"
        ),
        **{"data-usage-demo-id": demo.id},
    )
    if demo.source == "dash":
        return dac.Ribbon(card, text=text("dash", locale), color="blue")
    return card


def _api_table(component_name: str, locale="zh-cn"):
    component = api_index()[component_name]
    cell_display = {
        "ellipsis": {"showTitle": False},
        "render": {"function": "docs.apiTableCell"},
    }
    columns = [
        {
            "title": text("property", locale),
            "dataIndex": "property",
            "key": "property",
            "width": 180,
            "fixed": "left",
            **cell_display,
        },
        {
            "title": text("description", locale),
            "dataIndex": "description",
            "key": "description",
            "width": 420,
            **cell_display,
        },
        {
            "title": text("type", locale),
            "dataIndex": "type",
            "key": "type",
            "width": 420,
            **cell_display,
        },
        {
            "title": text("default", locale),
            "dataIndex": "default",
            "key": "default",
            "width": 180,
            **cell_display,
        },
        {
            "title": text("global_config", locale),
            "dataIndex": "global_config",
            "key": "global_config",
            "width": 200,
            **cell_display,
        },
    ]
    rows = [
        {
            **row,
            "key": row["property"],
            "description": component_api_description(
                component_name,
                row["property"],
                row["description"],
                locale,
            ),
            "type": row["python_type"],
            "default": row["effective_default"],
        }
        for row in component["props"]
    ]
    return html.Div(
        [
            dac.Title(component_name, level=4),
            dac.Table(
                id={"type": "usage-api-table", "index": component_name},
                className="[&_[data-dac-ref-target]]:!block [&_[data-dac-ref-target]]:!w-full",
                columns=columns,
                dataSource=rows,
                pagination=False,
                rowKey="property",
                size="small",
                scroll={"x": 1500},
                tableLayout="fixed",
            ),
        ],
        className="mb-8",
    )


def _demo_grid(entries):
    if not entries:
        return None

    if all(demo.id.startswith("pdf-") for demo, _ in entries):
        return html.Div(
            [html.Div(card, className="min-w-0") for _, card in entries],
            className="grid grid-cols-1 items-start gap-5 md:grid-cols-2",
        )

    return html.Div(
        [
            html.Div(
                card,
                className="mb-5 inline-block w-full break-inside-avoid",
                style={"columnSpan": "all"} if demo.wide else {},
            )
            for demo, card in entries
        ],
        className="columns-1 gap-5 xl:columns-2",
    )


def _document_layout(key: str, children: list[Component], locale: str) -> Component:
    anchors = DOCUMENT_ANCHORS.get(key)
    if anchors is None:
        return html.Div(children, className="mx-auto flex w-full max-w-[1680px] flex-col gap-6")

    anchor_items = anchors.get(locale, anchors["zh-cn"])
    return html.Div(
        [
            html.Div(children, className="min-w-0 flex flex-1 flex-col gap-6"),
            html.Aside(
                dac.Anchor(
                    affix=False,
                    targetContainer="#usage-content-scroll",
                    targetOffset=96,
                    items=[{"key": section, "href": f"#{section}", "title": title} for section, title in anchor_items],
                ),
                className="sticky top-6 hidden w-44 shrink-0 xl:block",
            ),
        ],
        className="mx-auto flex w-full max-w-[1680px] items-start gap-8",
    )


def _render_document(key: str, get_relative_path, locale="zh-cn"):
    _, markdown = load_document(key)
    markdown = localize_markdown(markdown, locale)
    markdown_class_name = "usage-markdown x-markdown-auto-theme" + {"pdf": " pdf-api-markdown"}.get(key, "")
    children: list[Component] = []
    pending_cards = []
    cursor = 0

    def flush_cards():
        grid = _demo_grid(pending_cards)
        if grid is not None:
            children.append(grid)
            pending_cards.clear()

    for match in DIRECTIVE.finditer(markdown):
        prose = markdown[cursor : match.start()]
        if prose.strip():
            flush_cards()
            children.append(dac.Markdown(prose, className=markdown_class_name))
        directive = match.group(1)
        payload = (match.group(2) or "").strip()
        if directive == "demo":
            demo = DEMOS.get(payload)
            if demo is None:
                raise KeyError(f"Unknown demo directive: {payload}")
            pending_cards.append((demo, demo_card(demo, get_relative_path, locale)))
        elif directive == "api":
            flush_cards()
            children.extend(_api_table(name.strip(), locale) for name in payload.split(","))
        elif directive == "section":
            flush_cards()
            children.append(html.Div(id=payload, className="scroll-mt-24"))
        else:
            flush_cards()
            children.append(dac.Empty(description=text("demo_pending", locale), image="simple", className="py-12"))
        cursor = match.end()

    tail = markdown[cursor:]
    if tail.strip():
        flush_cards()
        children.append(dac.Markdown(tail, className=markdown_class_name))
    flush_cards()
    return _document_layout(key, children, locale)


def _relative_path(prefix: str, path: str) -> str:
    return f"{prefix.rstrip('/')}{path}"


@lru_cache(maxsize=None)
def _render_document_json(key: str, locale: str, prefix: str) -> bytes:
    component = _render_document(key, lambda path: _relative_path(prefix, path), locale)
    return json.dumps(component, cls=PlotlyJSONEncoder, separators=(",", ":")).encode()


def render_document(key: str, get_relative_path, locale="zh-cn"):
    """Return a fresh serialized page tree backed by a process-local cache."""
    prefix = get_relative_path("/")
    return orjson.loads(_render_document_json(key, locale, prefix))


def clear_document_caches() -> None:
    _render_document_json.cache_clear()
    load_document.cache_clear()
    api_index.cache_clear()


def document_search_index(get_relative_path, locale="zh-cn"):
    result = []
    for page in PAGES_BY_KEY.values():
        result.append(
            {
                "key": page.key,
                "label": page_title(page, locale),
                "category": category_title(page.category, locale, CATEGORY_TITLES),
                "href": get_relative_path(f"/components/{page.key}"),
                "keywords": (f"{page.key} {page.title} {page_title(page, 'en-us')} {' '.join(page.components)}").lower(),
            }
        )
    return result
