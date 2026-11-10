"""Load Markdown pages and inject executable Dash documentation blocks."""

from __future__ import annotations

import json
import re
from functools import lru_cache
from html.parser import HTMLParser

import orjson
from dash import html
from dash.development.base_component import Component
from markdown_it import MarkdownIt
from plotly.utils import PlotlyJSONEncoder

import dash_antd_components as dac

from ..config import API_PATH
from ..layouts.registry import DEMOS
from .catalog import CATEGORY_TITLES, PAGES_BY_KEY
from .frontmatter import document_sources
from .i18n import category_title, component_api_description, demo_text, document_text, page_title, text

DIRECTIVE = re.compile(r"<!--\s*(demo|api|section):([^>]+?)\s*-->|<!--\s*empty-demo\s*-->")
I18N_BLOCK = re.compile(
    r"<!--\s*i18n:([^>]+?)\s*-->[ \t]*\n.*?"
    r"(?=\n(?:<!--\s*(?:i18n:|demo:|api:|section:|empty-demo\b)|##\s+API\b)|\Z)",
    re.DOTALL,
)
PARAMETER_TABLE_PAGES = frozenset({"markdown", "message", "anchor", "breadcrumb", "dropdown", "menu", "tree-select"})
PARAMETER_TABLE = re.compile(
    r"^\|[^\n]+\|\n\|(?:[ \t:-]+\|){4,5}[ \t]*\n(?:\|[^\n]+\|(?:\n|$))+",
    re.MULTILINE,
)

DOCUMENT_MARKDOWN = MarkdownIt()


class _APIHeadingParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_starttag(self, tag, attrs):
        self.parts.append(("start", tag, dict(attrs).get("id")))

    def handle_endtag(self, tag):
        self.parts.append(("end", tag, None))

    def handle_data(self, data):
        if data.strip():
            self.parts.append(("text", data.strip(), None))


def normalize_api_headings(markdown: str) -> str:
    """Give legacy HTML API headings the same navigation entry as Markdown."""
    lines = markdown.splitlines(keepends=True)
    for token in reversed(DOCUMENT_MARKDOWN.parse(markdown)):
        if token.type != "html_block" or not token.map:
            continue
        parser = _APIHeadingParser()
        parser.feed(token.content)
        if parser.parts in (
            [("start", "h2", "api"), ("text", "API", None), ("end", "h2", None)],
            [("start", "h2", None), ("text", "API", None), ("end", "h2", None)],
        ):
            lines[token.map[0] : token.map[1]] = ["<!-- section:api -->\n"]
    return "".join(lines)


def is_dash_adaptation_heading(title: str | None) -> bool:
    normalized = "".join((title or "").casefold().split())
    return normalized.startswith(("dash适配", "dashadaptation", "dashintegration"))


def prose_heading(prose: str):
    return next((token for token in DOCUMENT_MARKDOWN.parse(prose) if token.type == "heading_open"), None)


def without_prose_heading(prose: str) -> str:
    heading = prose_heading(prose)
    return "".join(prose.splitlines(keepends=True)[heading.map[1] :]) if heading and heading.map else prose


SINGLE_COLUMN_DEMO_PAGES = frozenset({"form", "table", "sheet", "chart", "infographic"})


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
    menu_items: list[dac.Dropdown.MenuItems] = [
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
            dac.Flex(
                [
                    dac.Flex(
                        [
                            dac.Title(title, level=4, className="m-0"),
                            dac.Text(description, type="secondary"),
                        ],
                        vertical=True,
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
                align="start",
                justify="space-between",
                gap=16,
                className="mb-5",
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
        id=f"api-{component_name}",
        className="scroll-mt-24",
    )


def demo_grid(entries, page_key: str | None = None):
    if not entries:
        return None

    if page_key in SINGLE_COLUMN_DEMO_PAGES:
        return html.Div(
            [html.Div(card, className="min-w-0") for _, card in entries],
            className="grid grid-cols-1 items-start gap-5",
        )

    if all(demo.id.startswith("pdf-") for demo, _ in entries):
        return html.Div(
            [html.Div(card, className="min-w-0") for _, card in entries],
            className="grid grid-cols-1 items-start gap-5 md:grid-cols-2",
        )

    def masonry_grid(cards):
        return dac.Masonry(
            items=[{"key": demo.id, "data": demo.id, "children": card} for demo, card in cards],
            columns={"xs": 1, "xl": 2},
            gutter=20,
            fresh=True,
            className="usage-demo-masonry w-full min-w-0",
            styles={"item": {"minWidth": 0}},
        )

    if not any(demo.id == "icon-catalog" for demo, _ in entries):
        return masonry_grid(entries)

    sections = []
    regular_cards = []
    for demo, card in entries:
        if demo.id == "icon-catalog":
            if regular_cards:
                sections.append(masonry_grid(regular_cards))
                regular_cards = []
            sections.append(html.Div(card, className="mb-5 w-full"))
        else:
            regular_cards.append((demo, card))
    if regular_cards:
        sections.append(masonry_grid(regular_cards))
    return html.Div(sections, className="w-full")


def document_layout(children: list[Component], anchor_items: list[dict]) -> Component:
    if not anchor_items:
        return dac.Flex(children, vertical=True, gap=24, className="mx-auto w-full max-w-[1680px]")

    return dac.Flex(
        [
            dac.Flex(children, vertical=True, gap=24, className="min-w-0 flex-1"),
            html.Div(
                html.Aside(
                    dac.Anchor(
                        affix=False,
                        targetContainer="#content-scroll",
                        targetOffset=96,
                        items=anchor_items,
                    ),
                    id="document-anchor",
                    className="fixed w-44 overflow-y-auto",
                ),
                className="hidden w-44 shrink-0 xl:block",
            ),
        ],
        align="start",
        gap=32,
        className="mx-auto w-full max-w-[1680px]",
    )


def document_prose_sections(prose: str):
    """Split at real Markdown headings, leaving fenced code and inline formatting intact."""
    lines = prose.splitlines(keepends=True)
    headings = []
    tokens = DOCUMENT_MARKDOWN.parse(prose)
    for index, token in enumerate(tokens):
        if token.type == "heading_open" and token.level == 0 and token.tag in {"h2", "h3"} and token.map:
            inline = tokens[index + 1]
            title = "".join(child.content for child in inline.children or [] if child.type in {"text", "code_inline"})
            headings.append((token.map[0], title))
    cursor = 0
    title = None
    for line, next_title in headings:
        if line > cursor:
            yield title, "".join(lines[cursor:line])
        cursor, title = line, next_title
    if cursor < len(lines):
        yield title, "".join(lines[cursor:])


def document_prose_navigation(prose, key, class_name, table_index, heading_count, *, omit_heading=False):
    children, anchors = [], []
    for title, section_prose in document_prose_sections(prose):
        blocks, count = document_prose_blocks(
            without_prose_heading(section_prose) if omit_heading else section_prose, key, class_name, table_index
        )
        table_index += count
        if title:
            heading_count += 1
            section = "api" if title == "API" else f"section-{heading_count}"
            anchors.append({"key": section, "href": f"#{section}", "title": title})
            children.append(dac.Flex(blocks, vertical=True, gap=24, id=section, className="min-w-0 scroll-mt-24"))
        else:
            children.extend(blocks)
    return children, anchors, table_index, heading_count


def document_directive_content(directive: str | None, payload: str, locale: str, markdown_class_name: str):
    if directive == "demo":
        demo = DEMOS.get(payload)
        if demo is None:
            raise KeyError(f"Unknown demo directive: {payload}")
        return demo, []
    if directive == "api":
        return None, [api_table(name.strip(), locale) for name in payload.split(",")]
    if directive == "section":
        if payload == "api":
            return None, [html.Div(dac.Markdown("## API", className=markdown_class_name), id="api", className="scroll-mt-24")]
        return None, [html.Div(id=payload, className="scroll-mt-24")]
    return None, [dac.Empty(description=text("demo_pending", locale), image="simple", className="py-12")]


def render_document_page(key: str, get_relative_path, locale="zh-cn"):
    _, markdown = load_document(key)
    markdown = normalize_api_headings(localize_markdown(markdown, locale))
    markdown_class_name = "usage-markdown x-markdown-auto-theme"
    children: list[Component] = [
        dac.Title(page_title(PAGES_BY_KEY[key], locale), level=1, style={"fontSize": 30}, className="mb-6")
    ]
    pending_cards = []
    cursor = 0
    parameter_table_count = 0
    anchor_items = []
    heading_count = 0
    adaptation_children = []
    adaptation_anchors = []
    has_adaptation_content = False

    def append_prose(prose: str) -> None:
        nonlocal parameter_table_count, heading_count, has_adaptation_content
        adaptation_level = None
        for title, section_prose in document_prose_sections(prose):
            heading = prose_heading(section_prose) if title else None
            level = int(heading.tag[1:]) if heading else 0
            is_adaptation = is_dash_adaptation_heading(title)
            if is_adaptation:
                adaptation_level = level
            elif title and adaptation_level is not None and level <= adaptation_level:
                adaptation_level = None
            blocks, anchors, parameter_table_count, heading_count = document_prose_navigation(
                section_prose,
                key,
                markdown_class_name,
                parameter_table_count,
                heading_count,
                omit_heading=is_adaptation,
            )
            if adaptation_level is not None:
                # Keep legacy section IDs, but merge duplicate adaptation headings.
                adaptation_children.extend(blocks)
                has_adaptation_content |= bool(without_prose_heading(section_prose).strip())
                if not is_adaptation:
                    adaptation_anchors.extend(anchors)
            else:
                children.extend(blocks)
                anchor_items.extend(anchors)

    def flush_cards():
        grid = demo_grid(pending_cards, key)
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
            anchor_items.append({"key": demo.id, "href": f"#demo-{demo.id}", "title": demo_text(demo, locale)[0]})
            pending_cards.append(
                (
                    demo,
                    html.Div(
                        demo_card(demo, get_relative_path, locale),
                        id=f"demo-{demo.id}",
                        className="min-w-0 scroll-mt-24",
                    ),
                )
            )
        else:
            flush_cards()
            if directive == "api" and not any(item["href"] == "#api" for item in anchor_items):
                children.extend(document_directive_content("section", "api", locale, markdown_class_name)[1])
                anchor_items.append({"key": "api", "href": "#api", "title": "API"})
            children.extend(blocks)
            if directive == "api":
                anchor_items.extend(
                    {"key": f"api-{name.strip()}", "href": f"#api-{name.strip()}", "title": name.strip()}
                    for name in payload.split(",")
                )
            elif directive == "section" and payload == "api":
                anchor_items.append({"key": "api", "href": "#api", "title": "API"})
        cursor = match.end()

    tail = markdown[cursor:]
    if tail.strip():
        flush_cards()
        append_prose(tail)
    flush_cards()
    if has_adaptation_content:
        children.append(
            dac.Flex(
                [dac.Title(text("dash_adaptation", locale), level=2), *adaptation_children],
                id="dash-adaptation",
                vertical=True,
                gap=24,
                className="min-w-0 scroll-mt-24",
            )
        )
        anchor_items.extend(
            [
                {"key": "dash-adaptation", "href": "#dash-adaptation", "title": text("dash_adaptation", locale)},
                *adaptation_anchors,
            ]
        )
    return document_layout(children, anchor_items)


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
