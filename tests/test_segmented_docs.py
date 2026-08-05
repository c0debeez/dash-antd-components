from __future__ import annotations

import re
from pathlib import Path

import pytest
from dash.development.base_component import Component

import dash_antd_components as dac
from docs.examples.data_display.segmented import DEMOS
from docs.examples.spec import FUNCTION_REFERENCE

ROOT = Path(__file__).resolve().parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-display" / "segmented.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Segmented.tsx"
DEMO_DIRECTIVE = re.compile(r"<!-- demo:([a-z0-9-]+) -->")

EXPECTED_DEMO_IDS = [
    "segmented-basic",
    "segmented-vertical",
    "segmented-block",
    "segmented-shape",
    "segmented-disabled",
    "segmented-controlled",
    "segmented-custom",
    "segmented-dynamic",
    "segmented-size",
    "segmented-with-icon",
    "segmented-icon-only",
    "segmented-with-name",
    "segmented-style-class",
    "segmented-dash-state",
]


def test_segmented_page_covers_current_official_examples_and_dash_state():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert [demo.id for demo in DEMOS] == EXPECTED_DEMO_IDS
    assert DEMO_DIRECTIVE.findall(markdown) == EXPECTED_DEMO_IDS
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.segmented.block-1 -->" in markdown
    assert "<!-- i18n:document.segmented.block-2 -->" in markdown
    assert "<!-- api:Segmented -->" in markdown


def test_segmented_examples_construct_and_use_auto_placement():
    assert all(isinstance(demo.layout(), Component) for demo in DEMOS)
    assert all(not demo.wide for demo in DEMOS)


def test_segmented_examples_do_not_stretch_unless_block_is_explicit():
    for demo in DEMOS:
        layout = demo.layout()
        components = [layout, *layout._traverse()]
        for component in (item for item in components if isinstance(item, dac.Segmented)):
            if getattr(component, "block", False):
                continue
            style = getattr(component, "style", None) or {}
            styles = getattr(component, "styles", None) or {}
            root_style = styles.get("root", {}) if isinstance(styles, dict) else {}
            has_function_style = isinstance(styles, dict) and "function" in styles
            assert style.get("width") == "fit-content" or root_style.get("width") is not None or has_function_style, demo.id


def test_segmented_examples_preserve_official_behavior():
    by_id = {demo.id: demo for demo in DEMOS}

    assert 'orientation="vertical"' in by_id["segmented-vertical"].python_source
    assert "block=True" in by_id["segmented-block"].python_source
    assert 'shape="round"' in by_id["segmented-shape"].python_source
    assert '"disabled": True' in by_id["segmented-disabled"].python_source
    assert "tooltip" in by_id["segmented-custom"].python_source
    assert 'icon="BarsOutlined"' in by_id["segmented-with-icon"].python_source
    assert 'styles={"function": "segmented.semanticStyles"}' in by_id["segmented-style-class"].python_source


def test_segmented_callbacks_and_function_source_are_focused():
    by_id = {demo.id: demo for demo in DEMOS}
    state = by_id["segmented-dash-state"]

    assert state.source == "dash"
    assert 'Input("segmented-state", "value")' in state.python_callback
    assert 'Input("segmented-state", "n_changes")' in state.python_callback

    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = set(re.findall(r"dacfuncs\.([A-Za-z_$][\w$]*\.[A-Za-z_$][\w$]*)\s*=", demo.javascript_source))
        assert definitions == references, demo.id


def test_segmented_fragment_resolves_semantic_functions_and_nested_slots():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")

    assert "resolveAntdProps(" in source
    assert 'normalizeItemSlots(resolved.options, ["label", "icon"]' in source
    assert "value: nextValue" in source
    assert "n_changes: (n_changes || 0) + 1" in source


@pytest.mark.skipif(
    "name" not in set(dac.Segmented(options=[])._prop_names),
    reason="Requires shared Segmented props and regenerated Python bindings.",
)
def test_segmented_official_name_prop_is_available_after_shared_integration():
    assert dac.Segmented(options=[], name="group").to_plotly_json()["props"]["name"] == "group"
