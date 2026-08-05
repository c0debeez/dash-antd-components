from __future__ import annotations

import re
from pathlib import Path

import pytest
from dash.development.base_component import Component

import dash_antd_components as dac
from docs.examples.data_entry import switch

ROOT = Path(__file__).parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "switch.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "Switch.tsx"
DEMO_DIRECTIVE = re.compile(r"<!-- demo:([a-z0-9-]+) -->")

EXPECTED_DEMO_IDS = [
    "switch-basic",
    "switch-text-icon",
    "switch-loading",
    "switch-disabled",
    "switch-size",
    "switch-style-class",
    "switch-dash-state",
]

EXTENDED_PROPS = {"clickedChecked", "defaultValue", "n_blur", "n_clicks", "n_focus"}
SWITCH_PROPS = set(dac.Switch()._prop_names)


def test_switch_page_covers_the_official_demo_sections():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert DEMO_DIRECTIVE.findall(markdown) == EXPECTED_DEMO_IDS
    assert [demo.id for demo in switch.DEMOS] == EXPECTED_DEMO_IDS
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.switch.block-1 -->" in markdown
    assert "<!-- i18n:document.switch.block-2 -->" in markdown


def test_switch_examples_are_executable_dash_layouts():
    assert all(isinstance(demo.layout(), Component) for demo in switch.DEMOS)

    text_props = switch.text_and_icon().to_plotly_json()["props"]["children"]
    semantic_props = switch.semantic_style().to_plotly_json()["props"]["children"][1].to_plotly_json()["props"]

    assert text_props[2].to_plotly_json()["props"]["checkedChildren"].to_plotly_json()["type"] == "Icon"
    assert semantic_props["styles"] == {"function": "switch.semanticStyles"}
    assert "switch.semanticStyles" in next(demo.javascript_source for demo in switch.DEMOS if demo.id == "switch-style-class")


def test_switch_fragment_resolves_slots_functions_and_dash_events():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")

    assert "resolveAntdProps(" in source
    assert "renderDashSlot(resolvedProps.checkedChildren)" in source
    assert "renderDashSlot(resolvedProps.unCheckedChildren)" in source
    assert "clickedChecked: checked" in source
    assert "n_clicks: (n_clicks || 0) + 1" in source
    assert "n_focus: (n_focus || 0) + 1" in source
    assert "n_blur: (n_blur || 0) + 1" in source


@pytest.mark.skipif(
    not EXTENDED_PROPS <= SWITCH_PROPS,
    reason="Requires shared Switch Props and regenerated Python bindings.",
)
def test_switch_extended_dash_api_serializes_official_aliases_and_event_state():
    props = dac.Switch(
        defaultValue=True,
        clickedChecked=None,
        n_clicks=0,
        n_focus=0,
        n_blur=0,
    ).to_plotly_json()["props"]

    assert props["defaultValue"] is True
    assert props["clickedChecked"] is None
    assert props["n_clicks"] == 0
