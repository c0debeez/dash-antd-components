from pathlib import Path

from dash import Dash, html

import dash_antd_components as dac
from docs.examples.data_display.card import CARD_JS, DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_card_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "card-simple",
        "card-size",
        "card-borderless",
        "card-flexible",
        "card-grid",
        "card-column",
        "card-inner",
        "card-loading",
        "card-meta",
        "card-tabs",
        "card-style-class",
        "card-dash-state",
    ]


def test_card_examples_only_use_supported_dash_props():
    for demo in DEMOS:
        demo.layout()

    by_id = {demo.id: demo for demo in DEMOS}
    grid = by_id["card-grid"].layout()
    assert isinstance(grid, dac.Card)
    assert len(grid.children) == 7
    assert isinstance(grid.children[0], dac.CardGrid)
    assert grid.children[1].hoverable is False

    meta = by_id["card-meta"].layout().children
    assert isinstance(meta, dac.CardMeta)
    assert isinstance(meta.avatar, dac.Avatar)
    assert all(getattr(action, "key", None) is None for action in by_id["card-loading"].layout().children[1].actions)


def test_card_tabs_and_loading_examples_have_real_dash_callbacks():
    by_id = {demo.id: demo for demo in DEMOS}
    tabs_callback = by_id["card-tabs"].python_callback
    loading_callback = by_id["card-loading"].python_callback
    state_callback = by_id["card-dash-state"].python_callback

    assert 'Input("card-tabs-first", "activeTabKey")' in tabs_callback
    assert 'Input("card-tabs-second", "activeTabKey")' in tabs_callback
    assert 'Input("card-loading-switch", "checked")' in loading_callback
    assert 'Output("card-loading-first", "loading")' in loading_callback
    assert 'Input("card-state", "n_tab_changes")' in state_callback
    assert by_id["card-dash-state"].source == "dash"


def test_card_semantic_styles_use_theme_tokens():
    assert "dacfuncs.card.semanticStyles =" in CARD_JS
    assert "var(--ant-color-primary-border)" in CARD_JS
    assert "var(--ant-color-primary-text)" in CARD_JS
    assert "var(--ant-color-fill-secondary)" in CARD_JS


def test_card_function_example_only_shows_its_referenced_javascript():
    demo = next(demo for demo in DEMOS if demo.id == "card-style-class")
    references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    shown = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}

    assert references == {"card.semanticStyles"}
    assert shown == references


def test_card_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-display/card.md").read_text(encoding="utf-8")

    assert [f"<!-- demo:{demo.id} -->" for demo in DEMOS] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.card.block-1 -->" in markdown
    assert "<!-- i18n:document.card.block-2 -->" in markdown
    assert "<!-- api:Card,CardGrid,CardMeta -->" in markdown


def test_card_fragment_resolves_functions_and_normalizes_tab_slots():
    source = (ROOT / "src/components/fragments/Card.tsx").read_text(encoding="utf-8")
    meta_source = (ROOT / "src/components/fragments/CardMeta.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in source
    assert 'normalizeItemSlots(resolved.tabList, ["label", "tab", "icon", "children"])' in source
    assert "setProps?.({ activeTabKey: nextActiveTabKey" in source
    assert "n_tab_changes: (n_tab_changes || 0) + 1" in source
    assert "React.Children.toArray" not in source
    assert "actions={renderDashSlot(actions) as React.ReactNode[]}" in source
    assert "resolveAntdProps(props as unknown as Record<string, unknown>)" in meta_source


def test_card_actions_do_not_read_react_key_as_a_prop(dash_duo):
    demo = next(demo for demo in DEMOS if demo.id == "card-meta")
    app = Dash(__name__, assets_folder=str(ROOT / "assets"))
    app.layout = html.Div(demo.layout())

    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-card-actions", timeout=30)

    assert dash_duo.get_logs() == []
