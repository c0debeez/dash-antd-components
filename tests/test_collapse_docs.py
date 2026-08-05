from __future__ import annotations

from pathlib import Path

from dash.development.base_component import Component

from docs.examples.data_display.collapse import COLLAPSE_JS, DEMOS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_collapse_page_covers_official_examples_and_dash_state():
    assert [demo.id for demo in DEMOS] == [
        "collapse-basic",
        "collapse-size",
        "collapse-accordion",
        "collapse-mix",
        "collapse-borderless",
        "collapse-custom",
        "collapse-no-arrow",
        "collapse-extra",
        "collapse-ghost",
        "collapse-collapsible",
        "collapse-style-class",
        "collapse-dash-state",
    ]
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)


def test_collapse_markdown_renders_every_demo_and_api():
    markdown = (ROOT / "docs/data-display/collapse.md").read_text(encoding="utf-8")

    assert "<!-- empty-demo -->" not in markdown
    assert all(f"<!-- demo:{demo.id} -->" in markdown for demo in DEMOS)
    assert "<!-- i18n:document.collapse.block-1 -->" in markdown
    assert "<!-- i18n:document.collapse.block-2 -->" in markdown
    assert "<!-- api:Collapse,CollapsePanel -->" in markdown


def test_collapse_named_functions_and_slots_are_resolved():
    source = (ROOT / "src/components/fragments/Collapse.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps" in source
    assert 'normalizeItemSlots(items, ["label", "children", "extra"]' in source
    assert "dacfuncs.collapse.caretIcon =" in COLLAPSE_JS
    assert "dacfuncs.collapse.semanticStyles =" in COLLAPSE_JS


def test_collapse_dash_demo_uses_explicit_state_callback():
    demo = next(item for item in DEMOS if item.id == "collapse-dash-state")

    assert demo.source == "dash"
    assert 'Input("collapse-state", "activeKey")' in demo.python_callback
    assert 'Input("collapse-state", "n_changes")' in demo.python_callback


def test_collapse_function_references_are_defined_by_their_demo_sources():
    expected = {"collapse.caretIcon", "collapse.semanticStyles"}
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for demo in DEMOS for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}

    assert references == expected
    assert references <= definitions
