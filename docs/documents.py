"""Load Markdown pages and inject executable Dash documentation blocks."""

from __future__ import annotations

import json
import re
from functools import lru_cache

from dash import html

import dash_antd_components as dac

from .catalog import CATEGORY_TITLES, PAGES_BY_KEY
from .docgen import API_PATH, DOCS_ROOT
from .examples import DEMOS
from .i18n import category_title, component_api_description, demo_text, normalize_locale, page_title, text

FRONTMATTER = re.compile(r"\A---\s*\n(.*?)\n---\s*\n", re.DOTALL)
DIRECTIVE = re.compile(r"<!--\s*(demo|api):([^>]+?)\s*-->|<!--\s*empty-demo\s*-->")
LOCALE_BLOCK = re.compile(r"<!--\s*locale:(zh-cn|en-us)\s*-->(.*?)<!--\s*/locale\s*-->", re.DOTALL)


@lru_cache(maxsize=1)
def api_index():
    return json.loads(API_PATH.read_text(encoding="utf-8"))["components"]


@lru_cache(maxsize=None)
def load_document(key: str):
    page = PAGES_BY_KEY[key]
    path = DOCS_ROOT / page.category / f"{key}.md"
    source = path.read_text(encoding="utf-8")
    match = FRONTMATTER.match(source)
    if not match:
        raise ValueError(f"Missing frontmatter in {path}")
    metadata = {}
    for line in match.group(1).splitlines():
        name, separator, raw_value = line.partition(":")
        if not separator:
            raise ValueError(f"Invalid frontmatter line in {path}: {line}")
        value = raw_value.strip()
        if value.startswith("[") and value.endswith("]"):
            value = [item.strip() for item in value[1:-1].split(",") if item.strip()]
        elif value.isdigit():
            value = int(value)
        metadata[name.strip()] = value
    return metadata, source[match.end() :]


def localize_markdown(markdown: str, locale="zh-cn") -> str:
    """Keep only the localized prose blocks for the requested document locale."""
    requested_locale = normalize_locale(locale)
    return LOCALE_BLOCK.sub(
        lambda match: match.group(2) if match.group(1) == requested_locale else "",
        markdown,
    )


def demo_card(demo, get_relative_path, locale="zh-cn"):
    title, description = demo_text(demo, locale)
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
                        dac.Button(icon=dac.Icon(icon="MoreOutlined"), type="text", shape="circle"),
                        id={"type": "usage-demo-more", "index": demo.id},
                        menu={
                            "selectable": True,
                            "items": [
                                {
                                    "key": "open",
                                    "icon": dac.Icon(icon="ExportOutlined"),
                                    "label": text("open_demo", locale),
                                    "href": get_relative_path(f"/examples/{demo.id}"),
                                    "target": "_blank",
                                },
                                {
                                    "key": "code",
                                    "icon": dac.Icon(icon="CodeOutlined"),
                                    "label": text("view_code", locale),
                                },
                            ],
                        },
                        trigger=["click"],
                        placement="bottomRight",
                    ),
                ],
                className="mb-5 flex items-start justify-between gap-4",
            ),
            demo.layout_for(locale),
        ],
        id=demo.id,
        className=(
            "scroll-mt-24 rounded-lg border border-solid border-slate-200 bg-white p-6 shadow-sm "
            "dark:border-[#303030] dark:bg-[#141414]"
        ),
        **{"data-usage-demo-id": demo.id},
    )
    if demo.source == "dash":
        return dac.Ribbon(card, text=text("dash", locale), color="blue")
    return card


def _api_table(component_name: str, locale="zh-cn"):
    component = api_index()[component_name]
    columns = [
        {
            "title": text("property", locale),
            "dataIndex": "property",
            "key": "property",
            "width": 180,
            "fixed": "left",
        },
        {"title": text("description", locale), "dataIndex": "description", "key": "description", "width": 420},
        {"title": text("type", locale), "dataIndex": "type", "key": "type", "width": 420},
        {
            "title": text("default", locale),
            "dataIndex": "default",
            "key": "default",
            "width": 180,
        },
        {
            "title": text("global_config", locale),
            "dataIndex": "global_config",
            "key": "global_config",
            "width": 200,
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
                columns=columns,
                dataSource=rows,
                pagination=False,
                rowKey="property",
                size="small",
                scroll={"x": 1500},
            ),
        ],
        className="mb-8",
    )


def _demo_columns(left_cards, right_cards):
    return html.Div(
        [
            html.Div(left_cards, className="flex min-w-0 flex-col gap-5"),
            html.Div(right_cards, className="flex min-w-0 flex-col gap-5"),
        ],
        className="grid grid-cols-1 items-start gap-5 xl:grid-cols-2",
    )


def _demo_grid(entries):
    if not entries:
        return None

    ant_cards = [card for demo, card in entries if demo.column == "auto" and demo.source != "dash"]
    dash_cards = [card for demo, card in entries if demo.column == "auto" and demo.source == "dash"]
    left_cards = [*ant_cards[::2], *dash_cards, *(card for demo, card in entries if demo.column == "left")]
    right_cards = [*ant_cards[1::2], *(card for demo, card in entries if demo.column == "right")]
    return _demo_columns(left_cards, right_cards)


def render_document(key: str, get_relative_path, locale="zh-cn", theme="light"):
    _, markdown = load_document(key)
    markdown = localize_markdown(markdown, locale)
    markdown_class_name = f"usage-markdown x-markdown-{'dark' if theme == 'dark' else 'light'}"
    children = []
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
        else:
            flush_cards()
            children.append(dac.Empty(description=text("demo_pending", locale), image="simple", className="py-12"))
        cursor = match.end()

    tail = markdown[cursor:]
    if tail.strip():
        flush_cards()
        children.append(dac.Markdown(tail, className=markdown_class_name))
    flush_cards()
    return html.Div(children, className="mx-auto flex w-full max-w-[1680px] flex-col gap-6")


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
