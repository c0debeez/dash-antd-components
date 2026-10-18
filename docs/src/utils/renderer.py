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
from .i18n import category_title, component_api_description, demo_text, document_text, page_title, text

DIRECTIVE = re.compile(r"<!--\s*(demo|api|pdf-api|section):([^>]+?)\s*-->|<!--\s*empty-demo\s*-->")
I18N_BLOCK = re.compile(
    r"<!--\s*i18n:([^>]+?)\s*-->[ \t]*\n.*?"
    r"(?=\n(?:<!--\s*(?:i18n:|demo:|api:|pdf-api:|section:|empty-demo\b)|##\s+API\b)|\Z)",
    re.DOTALL,
)
PARAMETER_TABLE_PAGES = frozenset({"markdown", "message", "anchor", "breadcrumb", "dropdown", "menu", "tree-select"})
PARAMETER_TABLE = re.compile(
    r"^\|[^\n]+\|\n\|(?:[ \t:-]+\|){4,5}[ \t]*\n(?:\|[^\n]+\|(?:\n|$))+",
    re.MULTILINE,
)

DOCUMENT_ANCHORS: dict[str, dict[str, list[tuple[str, str]]]] = {}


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
    content = demo.layout_for(locale)
    if demo.id.startswith(("pagination-", "transfer-")):
        content = html.Div(content, className=f"usage-{demo.id.split('-', 1)[0]}-demo")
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
                        id={"type": "demo-more", "index": demo.id},
                        menu={
                            "items": menu_items,
                        },
                        trigger=["click"],
                        placement="bottomRight",
                    ),
                ],
                className="mb-5 flex items-start justify-between gap-4",
            ),
            content,
        ],
        id=demo.id,
        className=(
            "min-w-0 scroll-mt-24 rounded-lg border border-solid border-[var(--ant-color-border-secondary)] "
            "bg-white p-6 shadow-[0_1px_3px_rgba(31,35,40,0.04)] dark:shadow-sm "
            "dark:border-[#262e38] dark:bg-[#161b22]"
        ),
        **{"data-usage-demo-id": demo.id},
    )
    if demo.source == "dash":
        return dac.Ribbon(card, text=text("dash", locale), color="blue")
    return card


def api_table_widget(columns, rows, index, scroll_width):
    """Render API cells with the shared single-line overflow tooltip behavior."""
    cell_display = {
        "ellipsis": {"showTitle": False},
        "render": {"function": "docs.apiTableCell"},
    }
    return dac.Table(
        id={"type": "api-table", "index": index},
        className="**:data-dac-ref-target:block! **:data-dac-ref-target:w-full!",
        columns=[{**column, **cell_display} for column in columns],
        dataSource=rows,
        pagination=False,
        rowKey="property",
        size="small",
        scroll={"x": scroll_width},
        tableLayout="fixed",
    )


def parameter_table_blocks(markdown: str, page_key: str, class_name: str, start_index: int = 0):
    """Render localized nested prop tables with the same cells as generated API tables."""
    fields = ("property", "description", "type", "default", "version")
    widths = (180, 420, 420, 180, 120)
    blocks = []
    cursor = 0
    table_count = 0

    def cell_text(value: str) -> str:
        return re.sub(r"\\([|<>])", r"\1", value.strip().replace("`", ""))

    for match in PARAMETER_TABLE.finditer(markdown):
        prose = markdown[cursor : match.start()]
        if prose.strip():
            blocks.append(dac.Markdown(prose, className=class_name))

        lines = match.group().splitlines()
        headers = [cell_text(cell) for cell in re.split(r"(?<!\\)\|", lines[0][1:-1])]
        column_count = len(headers)
        rows = [[cell_text(cell) for cell in re.split(r"(?<!\\)\|", line[1:-1])] for line in lines[2:]]
        if column_count not in (4, 5) or any(len(row) != column_count for row in rows):
            blocks.append(dac.Markdown(match.group(), className=class_name))
        else:
            columns = [
                {
                    "title": title,
                    "dataIndex": field,
                    "key": field,
                    "width": width,
                    **({"fixed": "left"} if field == "property" else {}),
                }
                for title, field, width in zip(headers, fields[:column_count], widths[:column_count], strict=True)
            ]
            data = [{**dict(zip(fields[:column_count], values, strict=True)), "key": values[0]} for values in rows]
            blocks.append(
                api_table_widget(columns, data, f"{page_key}-params-{start_index + table_count}", sum(widths[:column_count]))
            )
            table_count += 1
        cursor = match.end()

    tail = markdown[cursor:]
    if tail.strip():
        blocks.append(dac.Markdown(tail, className=class_name))
    return blocks, table_count


def document_prose_blocks(prose: str, page_key: str, class_name: str, table_index: int):
    if page_key in PARAMETER_TABLE_PAGES:
        return parameter_table_blocks(prose, page_key, class_name, table_index)
    return [dac.Markdown(prose, className=class_name)], 0


def api_table(component_name: str, locale="zh-cn"):
    component = api_index()[component_name]
    columns = [
        {
            "title": text("property", locale),
            "dataIndex": "property",
            "key": "property",
            "width": 180,
            "fixed": "left",
        },
        {
            "title": text("description", locale),
            "dataIndex": "description",
            "key": "description",
            "width": 420,
        },
        {
            "title": text("type", locale),
            "dataIndex": "type",
            "key": "type",
            "width": 420,
        },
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
            api_table_widget(columns, rows, component_name, 1500),
        ],
        className="mb-8",
    )


def pdf_api_blocks(component_name: str, locale: str, markdown_class_name: str):
    """Keep the PDF Markdown source for MCP, but render its API tables like DAC."""
    from ..layouts.extensions.pdf.api import component_api_markdown

    markdown = component_api_markdown(locale, component_name)
    table_pattern = re.compile(
        r"^\|[^\n]+\|\n\|(?:[ \t:-]+\|){4}[ \t]*\n(?:\|[^\n]+\|(?:\n|$))+",
        re.MULTILINE,
    )
    fields = ("property", "description", "type", "default")
    widths = (180, 420, 420, 180)
    columns = [
        {
            "title": text(field, locale),
            "dataIndex": field,
            "key": field,
            "width": width,
            **({"fixed": "left"} if field == "property" else {}),
        }
        for field, width in zip(fields, widths, strict=True)
    ]
    blocks = []
    cursor = 0
    for index, match in enumerate(table_pattern.finditer(markdown)):
        prose = markdown[cursor : match.start()]
        if prose.strip():
            blocks.append(dac.Markdown(prose, className=markdown_class_name))
        rows = []
        for line in match.group().splitlines()[2:]:
            # Python union types contain escaped pipes in the Markdown source.
            cells = re.split(r"(?<!\\)\|", line.strip()[1:-1])
            values = [cell.strip().replace(r"\|", "|").strip("`") for cell in cells]
            row = dict(zip(fields, values, strict=True))
            rows.append({**row, "key": row["property"]})
        blocks.append(api_table_widget(columns, rows, f"pdf-{component_name}-{index}", sum(widths)))
        cursor = match.end()
    tail = markdown[cursor:]
    if tail.strip():
        blocks.append(dac.Markdown(tail, className=markdown_class_name))
    return blocks


def demo_grid(entries):
    if not entries:
        return None

    if all(demo.id.startswith("pdf-") for demo, _ in entries):
        return html.Div(
            [html.Div(card, className="min-w-0") for _, card in entries],
            className="grid grid-cols-1 items-start gap-5 md:grid-cols-2",
        )

    def columns_grid(cards):
        return html.Div(
            [html.Div(card, className="mb-5 inline-block w-full min-w-0 break-inside-avoid") for card in cards],
            className="columns-1 gap-5 xl:columns-2",
        )

    if not any(demo.id == "icon-catalog" for demo, _ in entries):
        return columns_grid([card for _, card in entries])

    sections = []
    regular_cards = []
    for demo, card in entries:
        if demo.id == "icon-catalog":
            if regular_cards:
                sections.append(columns_grid(regular_cards))
                regular_cards = []
            sections.append(html.Div(card, className="mb-5 w-full"))
        else:
            regular_cards.append(card)
    if regular_cards:
        sections.append(columns_grid(regular_cards))
    return html.Div(sections, className="w-full")


def document_layout(key: str, children: list[Component], locale: str) -> Component:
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
                    targetContainer="#content-scroll",
                    targetOffset=96,
                    items=[{"key": section, "href": f"#{section}", "title": title} for section, title in anchor_items],
                ),
                className="sticky top-6 hidden w-44 shrink-0 xl:block",
            ),
        ],
        className="mx-auto flex w-full max-w-[1680px] items-start gap-8",
    )


def document_directive_content(directive: str | None, payload: str, locale: str, markdown_class_name: str):
    if directive == "demo":
        demo = DEMOS.get(payload)
        if demo is None:
            raise KeyError(f"Unknown demo directive: {payload}")
        return demo, []
    if directive == "api":
        return None, [api_table(name.strip(), locale) for name in payload.split(",")]
    if directive == "pdf-api":
        return None, pdf_api_blocks(payload, locale, markdown_class_name)
    if directive == "section":
        return None, [html.Div(id=payload, className="scroll-mt-24")]
    return None, [dac.Empty(description=text("demo_pending", locale), image="simple", className="py-12")]


def render_document_page(key: str, get_relative_path, locale="zh-cn"):
    _, markdown = load_document(key)
    markdown = localize_markdown(markdown, locale)
    markdown_class_name = "usage-markdown x-markdown-auto-theme" + (
        " pdf-api-markdown" if key == "pdf" or key.startswith("pdf-api") else ""
    )
    children: list[Component] = []
    pending_cards = []
    cursor = 0
    parameter_table_count = 0

    def append_prose(prose: str) -> None:
        nonlocal parameter_table_count
        blocks, count = document_prose_blocks(prose, key, markdown_class_name, parameter_table_count)
        children.extend(blocks)
        parameter_table_count += count

    def flush_cards():
        grid = demo_grid(pending_cards)
        if grid is not None:
            children.append(grid)
            pending_cards.clear()

    for match in DIRECTIVE.finditer(markdown):
        prose = markdown[cursor : match.start()]
        if prose.strip():
            flush_cards()
            append_prose(prose)
        directive = match.group(1)
        payload = (match.group(2) or "").strip()
        demo, blocks = document_directive_content(directive, payload, locale, markdown_class_name)
        if demo is not None:
            pending_cards.append((demo, demo_card(demo, get_relative_path, locale)))
        else:
            flush_cards()
            children.extend(blocks)
        cursor = match.end()

    tail = markdown[cursor:]
    if tail.strip():
        flush_cards()
        append_prose(tail)
    flush_cards()
    return document_layout(key, children, locale)


def relative_path(prefix: str, path: str) -> str:
    return f"{prefix.rstrip('/')}{path}"


@lru_cache(maxsize=None)
def render_document_json(key: str, locale: str, prefix: str) -> bytes:
    component = render_document_page(key, lambda path: relative_path(prefix, path), locale)
    return json.dumps(component, cls=PlotlyJSONEncoder, separators=(",", ":")).encode()


def render_document(key: str, get_relative_path, locale="zh-cn"):
    """Return a fresh serialized page tree backed by a process-local cache."""
    prefix = get_relative_path("/")
    return orjson.loads(render_document_json(key, locale, prefix))


def clear_document_caches() -> None:
    render_document_json.cache_clear()
    load_document.cache_clear()
    api_index.cache_clear()
    document_search_index.cache_clear()


@lru_cache(maxsize=8)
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
    return tuple(result)
