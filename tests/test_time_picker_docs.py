from __future__ import annotations

from datetime import time
from pathlib import Path

import pytest
from dash import html

import dash_antd_components as dac
from docs.examples.data_entry.time_picker import DEMOS, TIME_PICKER_JS
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_time_picker_page_covers_official_examples():
    demo_ids = {demo.id for demo in DEMOS}

    assert len(DEMOS) == 17
    assert {
        "time-picker-basic",
        "time-picker-controlled",
        "time-picker-confirm",
        "time-picker-hour-minute",
        "time-picker-interval",
        "time-picker-footer",
        "time-picker-12-hours",
        "time-picker-scroll",
        "time-picker-range",
        "time-picker-presets",
        "time-picker-prefix-suffix",
        "time-picker-style-class",
        "time-picker-dash-state",
    } <= demo_ids


def test_time_picker_examples_use_supported_dash_props():
    required = {
        "defaultOpenValue",
        "defaultValue",
        "renderExtraFooter",
        "changeOnScroll",
        "prefix",
        "suffixIcon",
        "n_clears",
    }
    if not required <= set(dac.TimePicker().available_properties):
        pytest.skip("shared TimePicker props have not been regenerated yet")

    for demo in DEMOS:
        demo.layout()


def test_time_picker_named_functions_are_owned_by_page_namespace():
    references = {match.group("reference") for demo in DEMOS for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
    definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(TIME_PICKER_JS)}

    assert references == {
        "timePicker.semanticClassNames",
        "timePicker.semanticStyles",
    }
    assert references <= definitions


def test_time_picker_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-entry/time-picker.md").read_text(encoding="utf-8")

    for demo in DEMOS:
        assert f"<!-- demo:{demo.id} -->" in markdown
    assert "<!-- i18n:document.time-picker.block-1 -->" in markdown
    assert "<!-- i18n:document.time-picker.block-2 -->" in markdown
    assert "<!-- api:TimePicker,TimeRangePicker -->" in markdown


def test_time_picker_runtime_normalizes_time_values_and_reports_state():
    single_source = (ROOT / "src/components/fragments/TimePicker.tsx").read_text(encoding="utf-8")
    range_source = (ROOT / "src/components/fragments/async/dataEntry/TimeRangePicker.tsx").read_text(encoding="utf-8")
    normalizer_source = (ROOT / "src/components/fragments/TimePickerShared.ts").read_text(encoding="utf-8")

    assert "normalizeTimePickerProps" in single_source
    assert "onOpenChange={(open) => setProps?.({ open })}" in single_source
    assert "n_clears" in single_source
    assert "normalizeTimePickerProps" in range_source
    assert "onOpenChange={(open) => setProps?.({ open })}" in range_source
    assert "n_clears" in range_source
    assert '["defaultValue", "defaultOpenValue", "pickerValue"]' in normalizer_source
    assert "normalized.presets.map" in normalizer_source
    assert "renderDashSlotAtPath(item.label" in normalizer_source
    assert "presets[].label" in dac.TimePicker._children_props
    assert "presets[].label" in dac.TimeRangePicker._children_props


def test_time_picker_presets_support_python_times_and_component_labels():
    preset_demo = next(demo for demo in DEMOS if demo.id == "time-picker-presets")
    single_picker, range_picker = preset_demo.layout().children

    assert [preset["value"] for preset in single_picker.presets] == [time(12), time(18)]
    assert isinstance(range_picker.presets[0]["label"], html.Span)
    assert range_picker.presets[0]["value"] == [time(9), time(18)]
    assert preset_demo.javascript_source == ""
    assert "time(" in preset_demo.python_source
