from __future__ import annotations

import re
from pathlib import Path

import pytest

import dash_antd_components as dac
from docs.examples.data_entry import input_number

ROOT = Path(__file__).parents[1]
MARKDOWN_PATH = ROOT / "docs" / "data-entry" / "input-number.md"
FRAGMENT_PATH = ROOT / "src" / "components" / "fragments" / "InputNumber.tsx"
DEMO_DIRECTIVE = re.compile(r"<!-- demo:([a-z0-9-]+) -->")
FUNCTION_REFERENCE = re.compile(r'"function": "([^"]+)"')

EXPECTED_DEMO_IDS = [
    "input-number-basic",
    "input-number-disabled",
    "input-number-formatter",
    "input-number-wheel",
    "input-number-spinner",
    "input-number-prefix-suffix",
    "input-number-controls",
    "input-number-focus",
    "input-number-size",
    "input-number-digit",
    "input-number-keyboard",
    "input-number-variant",
    "input-number-out-of-range",
    "input-number-status",
    "input-number-style-class",
    "input-number-dash-state",
]

EXTENDED_PROPS = {"mode", "n_steps", "stepInfo", "stepValue"}
INPUT_NUMBER_PROPS = set(dac.InputNumber()._prop_names)


def test_input_number_document_covers_the_official_public_examples():
    markdown = MARKDOWN_PATH.read_text(encoding="utf-8")

    assert DEMO_DIRECTIVE.findall(markdown) == EXPECTED_DEMO_IDS
    assert [demo.id for demo in input_number.DEMOS] == EXPECTED_DEMO_IDS
    assert "<!-- empty-demo -->" not in markdown
    assert "<!-- i18n:document.input-number.block-1 -->" in markdown
    assert "<!-- i18n:document.input-number.block-2 -->" in markdown


def test_input_number_examples_serialize_component_slots_and_function_references():
    formatter_props = input_number.formatter().to_plotly_json()["props"]["children"][0].to_plotly_json()["props"]
    prefix_suffix_props = input_number.prefix_suffix().to_plotly_json()["props"]["children"]
    status_props = input_number.status().to_plotly_json()["props"]["children"][2].to_plotly_json()["props"]
    semantic_props = input_number.semantic_style().to_plotly_json()["props"]["children"][1].to_plotly_json()["props"]

    assert formatter_props["formatter"] == {"function": "inputNumber.currencyFormatter"}
    assert formatter_props["parser"] == {"function": "inputNumber.currencyParser"}
    assert prefix_suffix_props[1].to_plotly_json()["type"] == "CompactSpace"
    assert status_props["prefix"].to_plotly_json()["type"] == "Icon"
    assert semantic_props["styles"] == {"function": "inputNumber.semanticStyles"}


def test_input_number_javascript_source_is_scoped_to_each_example():
    formatter_demo = next(demo for demo in input_number.DEMOS if demo.id == "input-number-formatter")
    semantic_demo = next(demo for demo in input_number.DEMOS if demo.id == "input-number-style-class")

    assert "inputNumber.currencyFormatter" in formatter_demo.javascript_source
    assert "inputNumber.percentParser" in formatter_demo.javascript_source
    assert "inputNumber.semanticStyles" not in formatter_demo.javascript_source
    assert "inputNumber.semanticStyles" in semantic_demo.javascript_source
    assert "inputNumber.currencyFormatter" not in semantic_demo.javascript_source


def test_input_number_function_references_are_defined_by_each_example():
    referenced = set()
    for demo in input_number.DEMOS:
        references = set(FUNCTION_REFERENCE.findall(demo.python_source))
        referenced.update(references)
        for reference in references:
            assert f"dacfuncs.{reference} = function" in demo.javascript_source

    assert referenced == {
        "inputNumber.currencyFormatter",
        "inputNumber.currencyParser",
        "inputNumber.percentFormatter",
        "inputNumber.percentParser",
        "inputNumber.semanticStyles",
    }


def test_input_number_fragment_resolves_functions_slots_and_step_events():
    source = FRAGMENT_PATH.read_text(encoding="utf-8")

    assert "resolveProp(" in source
    assert "renderDashSlot(resolvedAntdProps.prefix" in source
    assert "renderDashSlot(resolvedAntdProps.suffix" in source
    assert "renderDashSlot(resolvedAntdProps.controls.upIcon" in source
    assert "stepValue," in source
    assert "stepInfo," in source
    assert "n_steps: (n_steps || 0) + 1" in source
    assert "withDefaultConfigProvider(" in source


@pytest.mark.skipif(
    not EXTENDED_PROPS <= INPUT_NUMBER_PROPS,
    reason="Requires shared InputNumber Props and regenerated Python bindings.",
)
def test_input_number_extended_dash_api_serializes_spinner_controls_and_step_state():
    props = dac.InputNumber(
        mode="spinner",
        controls={
            "upIcon": dac.Icon(icon="ArrowUpOutlined"),
            "downIcon": dac.Icon(icon="ArrowDownOutlined"),
        },
        min="0",
        max="10",
        stringMode=True,
        n_steps=0,
        stepValue=None,
        stepInfo=None,
    ).to_plotly_json()["props"]

    assert props["mode"] == "spinner"
    assert props["controls"]["upIcon"].to_plotly_json()["type"] == "Icon"
    assert props["min"] == "0"
    assert props["max"] == "10"
    assert props["n_steps"] == 0
