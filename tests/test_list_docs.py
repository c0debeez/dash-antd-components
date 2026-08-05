from pathlib import Path

from docs.examples.data_display.list import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]


def test_list_markdown_tracks_examples_and_api():
    markdown = (ROOT / "docs" / "data-display" / "list.md").read_text(encoding="utf-8")
    expected_ids = [
        "list-simple",
        "list-basic",
        "list-load-more",
        "list-vertical",
        "list-pagination",
        "list-grid",
        "list-responsive",
        "list-empty",
        "list-style-class",
        "list-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- api:List,ListItem,ListItemMeta -->" in markdown
    assert "<!-- i18n:document.list.block-1 -->" in markdown
    assert "<!-- i18n:document.list.block-2 -->" in markdown


def test_list_components_follow_dash_conversion_contract():
    props = (ROOT / "src" / "props" / "list.ts").read_text(encoding="utf-8")
    list_fragment = (ROOT / "src" / "components" / "fragments" / "List.tsx").read_text(encoding="utf-8")
    item_fragment = (ROOT / "src" / "components" / "fragments" / "ListItem.tsx").read_text(encoding="utf-8")
    meta_fragment = (ROOT / "src" / "components" / "fragments" / "ListItemMeta.tsx").read_text(encoding="utf-8")

    assert "export interface ListProps" in props
    assert "export interface ListItemProps" in props
    assert "export interface ListItemMetaProps" in props
    assert "renderItem?: FunctionProps" in props
    assert "resolveAntdProps" in list_fragment
    assert "current: nextCurrent" in list_fragment
    assert "pageSize: nextPageSize" in list_fragment
    assert "renderDashSlot(actions)" in item_fragment
    assert "n_clicks: (n_clicks || 0) + 1" in item_fragment
    assert "renderDashSlot(avatar)" in meta_fragment


def test_list_examples_cover_official_behaviors_and_dash_events():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'sized_list("small")' in by_id["list-simple"].python_source
    assert 'sized_list("large")' in by_id["list-simple"].python_source
    assert "dac.ListItemMeta(" in by_id["list-basic"].python_source
    assert "actions=[" in by_id["list-vertical"].python_source
    assert "extra=dac.Image(" in by_id["list-vertical"].python_source
    assert '"column": 4' in by_id["list-grid"].python_source
    assert '"xs": 1' in by_id["list-responsive"].python_source
    assert 'locale={"emptyText": dac.Empty(' in by_id["list-empty"].python_source
    assert 'Output("list-load-more", "children")' in by_id["list-load-more"].python_callback
    assert 'Input("list-pagination", "current")' in by_id["list-pagination"].python_callback
    assert 'Input({"type": "list-clickable-item", "index": ALL}, "n_clicks")' in by_id["list-dash-state"].python_callback


def test_list_examples_do_not_require_named_browser_functions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}

    assert references == set()
    assert all(not demo.javascript_source for demo in DEMOS)
