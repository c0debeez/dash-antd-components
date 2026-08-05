from pathlib import Path

from docs.examples.data_entry.transfer import DEMOS, TRANSFER_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_transfer_markdown_tracks_official_examples_and_dash_state():
    markdown = (ROOT / "docs" / "data-entry" / "transfer.md").read_text(encoding="utf-8")
    expected_ids = [
        "transfer-basic",
        "transfer-one-way",
        "transfer-search",
        "transfer-advanced",
        "transfer-custom-item",
        "transfer-actions",
        "transfer-pagination",
        "transfer-select-all-labels",
        "transfer-status",
        "transfer-style-class",
        "transfer-dash-state",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.transfer.block-1 -->" in markdown
    assert "<!-- i18n:document.transfer.block-2 -->" in markdown
    assert "<!-- api:Transfer -->" in markdown


def test_transfer_examples_cover_current_official_serializable_api():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'titles=["源列表", "目标列表"]' in by_id["transfer-basic"].python_source
    assert "oneWay=True" in by_id["transfer-one-way"].python_source
    assert '"function": "transfer.filterDescription"' in by_id["transfer-search"].python_source
    assert 'actions=["向右", "向左"]' in by_id["transfer-advanced"].python_source
    assert '"function": "transfer.renderFooter"' in by_id["transfer-advanced"].python_source
    assert '"function": "transfer.renderItem"' in by_id["transfer-custom-item"].python_source
    assert 'actions=["移动到右侧", "移动到左侧"]' in by_id["transfer-actions"].python_source
    assert '"pageSize": 5' in by_id["transfer-pagination"].python_source
    assert '"function": "transfer.targetSelectAllLabel"' in by_id["transfer-select-all-labels"].python_source
    assert 'status="error"' in by_id["transfer-status"].python_source
    assert '"function": "transfer.warningStyles"' in by_id["transfer-style-class"].python_source


def test_transfer_function_sources_are_focused_per_demo():
    by_id = {demo.id: demo for demo in DEMOS}

    assert "dacfuncs.transfer.filterDescription" in by_id["transfer-search"].javascript_source
    assert "dacfuncs.transfer.renderItem" not in by_id["transfer-search"].javascript_source
    assert "dacfuncs.transfer.renderDescription" in by_id["transfer-advanced"].javascript_source
    assert "dacfuncs.transfer.renderFooter" in by_id["transfer-advanced"].javascript_source
    assert "dacfuncs.transfer.warningStyles" in by_id["transfer-style-class"].javascript_source


def test_transfer_function_references_have_page_definitions():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(TRANSFER_JS)}

    assert references == {
        "transfer.filterDescription",
        "transfer.renderDescription",
        "transfer.renderFooter",
        "transfer.renderItem",
        "transfer.targetSelectAllLabel",
        "transfer.warningStyles",
    }
    assert references <= definitions


def test_transfer_fragment_maps_json_safe_dash_events_and_function_props():
    source = (ROOT / "src" / "components" / "fragments" / "Transfer.tsx").read_text(encoding="utf-8")

    assert "resolveProp(render, context)" in source
    assert "resolveAntdProps" in source
    assert "sourceSelectedKeys: nextSourceSelectedKeys" in source
    assert "targetSelectedKeys: nextTargetSelectedKeys" in source
    assert "searchDirection: direction" in source
    assert "scrollLeft: event.currentTarget.scrollLeft" in source
    assert "scrollTop: event.currentTarget.scrollTop" in source
    assert "n_selection_changes: (n_selection_changes || 0) + 1" in source
    assert "n_searches: (n_searches || 0) + 1" in source
    assert "n_scrolls: (n_scrolls || 0) + 1" in source
