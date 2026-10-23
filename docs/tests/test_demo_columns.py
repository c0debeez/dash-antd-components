from types import SimpleNamespace

import pytest
from dash import html
from src.utils.renderer import SINGLE_COLUMN_DEMO_PAGES, demo_card, demo_grid

import dash_antd_components as dac

from .component_helpers import component_props


def test_wide_examples_use_the_shared_two_column_layout():
    entries = [
        (SimpleNamespace(id="table-drag", wide=True), html.Div()),
        (SimpleNamespace(id="pagination-size", wide=False), html.Div()),
    ]
    grid = demo_grid(entries)
    assert isinstance(grid, dac.Masonry)
    assert component_props(grid)["columns"] == {"xs": 1, "xl": 2}
    assert component_props(grid)["gutter"] == 20
    assert component_props(grid)["fresh"] is True
    assert [item["key"] for item in component_props(grid)["items"]] == [demo.id for demo, _ in entries]
    assert [item["children"] for item in component_props(grid)["items"]] == [card for _, card in entries]
    assert all("column" not in item for item in component_props(grid)["items"])


@pytest.mark.parametrize("page_key", sorted(SINGLE_COLUMN_DEMO_PAGES))
def test_complex_component_examples_use_one_column(page_key):
    cards = [html.Div("First"), html.Div("Second")]
    entries = [(SimpleNamespace(id=f"{page_key}-{index}"), card) for index, card in enumerate(cards)]
    grid = demo_grid(entries, page_key)
    assert component_props(grid)["className"] == "grid grid-cols-1 items-start gap-5"
    assert [component_props(child)["children"] for child in component_props(grid)["children"]] == cards
    assert all(child.className == "min-w-0" for child in component_props(grid)["children"])


def test_pagination_cards_scope_overflow_styles_to_the_example():
    from src.layouts.navigation.pagination.layout import DEMOS

    demo = next(demo for demo in DEMOS if demo.id == "pagination-size")
    card = demo_card(demo, lambda path: path)
    assert component_props(card)["children"][-1].className == "usage-pagination-demo"
