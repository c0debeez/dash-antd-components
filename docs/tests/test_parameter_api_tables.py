"""Nested component prop tables use the same overflow display as generated API tables."""

import pytest
from dash.development.base_component import Component
from src.utils.renderer import PARAMETER_TABLE, load_document, localize_markdown, render_document_page

from .component_helpers import component_props

TABLE_COUNTS = {
    "markdown": 3,
    "message": 1,
    "anchor": 1,
    "breadcrumb": 2,
    "dropdown": 3,
    "menu": 4,
    "tree-select": 2,
}


def descendants(node):
    if isinstance(node, Component):
        yield node
        yield from descendants(getattr(node, "children", None))
    elif isinstance(node, (list, tuple)):
        for child in node:
            yield from descendants(child)


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
@pytest.mark.parametrize("page_key,expected_count", TABLE_COUNTS.items())
def test_nested_parameter_tables_share_api_cell_display(page_key, expected_count, locale):
    _, markdown = load_document(page_key)
    source = localize_markdown(markdown, locale)
    assert len(list(PARAMETER_TABLE.finditer(source))) == expected_count

    page = render_document_page(page_key, lambda path: path, locale)
    tables = [
        node
        for node in descendants(page)
        if node.__class__.__name__ == "Table"
        and isinstance(getattr(node, "id", None), dict)
        and component_props(node)["id"].get("index", "").startswith(f"{page_key}-params-")
    ]
    assert len(tables) == expected_count
    assert len({component_props(table)["id"]["index"] for table in tables}) == expected_count
    for table in tables:
        assert component_props(table)["tableLayout"] == "fixed"
        assert component_props(table)["pagination"] is False
        assert component_props(table)["rowKey"] == "property"
        assert len(component_props(table)["columns"]) in (4, 5)
        assert all(column["ellipsis"] == {"showTitle": False} for column in component_props(table)["columns"])
        assert all(column["render"] == {"function": "docs.apiTableCell"} for column in component_props(table)["columns"])
        assert all(row["key"] == row["property"] for row in component_props(table)["dataSource"])
        assert all(r"\|" not in str(value) for row in component_props(table)["dataSource"] for value in row.values())

    if page_key == "message":
        assert component_props(tables[0])["columns"][-1]["title"] in ("版本", "Version")
    if page_key == "markdown" and locale == "zh-cn":
        assert "Partial<Record<" in component_props(tables[0])["dataSource"][1]["type"]
