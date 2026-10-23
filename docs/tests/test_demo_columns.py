from types import SimpleNamespace

import pytest
from dash import html
from src.utils.renderer import SINGLE_COLUMN_DEMO_PAGES, demo_card, demo_grid


def test_wide_examples_use_the_shared_two_column_layout():
    entries = [
        (SimpleNamespace(id="table-drag", wide=True), html.Div()),
        (SimpleNamespace(id="pagination-size", wide=False), html.Div()),
    ]
    grid = demo_grid(entries)
    assert "xl:columns-2" in grid.className
    assert len(grid.children) == 2
    assert all("min-w-0" in child.className for child in grid.children)


@pytest.mark.parametrize("page_key", sorted(SINGLE_COLUMN_DEMO_PAGES))
def test_complex_component_examples_use_one_column(page_key):
    cards = [html.Div("First"), html.Div("Second")]
    entries = [(SimpleNamespace(id=f"{page_key}-{index}"), card) for index, card in enumerate(cards)]
    grid = demo_grid(entries, page_key)
    assert grid.className == "grid grid-cols-1 items-start gap-5"
    assert [child.children for child in grid.children] == cards
    assert all(child.className == "min-w-0" for child in grid.children)


def test_pagination_cards_scope_overflow_styles_to_the_example():
    from src.layouts.navigation.pagination.layout import DEMOS

    demo = next(demo for demo in DEMOS if demo.id == "pagination-size")
    card = demo_card(demo, lambda path: path)
    assert card.children[-1].className == "usage-pagination-demo"
