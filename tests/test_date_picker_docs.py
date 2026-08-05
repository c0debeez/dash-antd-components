from __future__ import annotations

import re
from datetime import date, datetime, timedelta
from pathlib import Path

from dash import html

import dash_antd_components as dac
from docs.examples.data_entry.date_picker import DATE_JS, DEMOS

ROOT = Path(__file__).resolve().parents[1]


def test_date_picker_page_covers_official_core_examples():
    demo_ids = {demo.id for demo in DEMOS}

    assert len(DEMOS) == 22
    assert {
        "date-picker-basic",
        "date-picker-range",
        "date-picker-multiple",
        "date-picker-confirm",
        "date-picker-time",
        "date-picker-mask",
        "date-picker-limits",
        "date-picker-disabled-date",
        "date-picker-limited-range",
        "date-picker-presets",
        "date-picker-style-class",
        "date-picker-dash-state",
    } <= demo_ids


def test_date_picker_examples_only_use_supported_dash_props():
    for demo in DEMOS:
        demo.layout()

    multiple = next(demo for demo in DEMOS if demo.id == "date-picker-multiple").layout()
    first_picker = multiple.children[0]
    assert isinstance(first_picker, dac.DatePicker)
    assert first_picker.multiple is True
    assert first_picker.value == ["2026-07-01", "2026-07-03", "2026-07-05"]


def test_date_picker_named_functions_are_owned_by_the_page_namespace():
    assert "dacfuncs.datePicker.disablePastDate =" in DATE_JS
    assert "dacfuncs.datePicker.disabledRangeTime =" in DATE_JS
    assert "dacfuncs.datePicker.disabled7Days =" in DATE_JS
    assert "dacfuncs.datePicker.semanticStyles =" in DATE_JS


def test_date_picker_named_functions_are_loaded_by_the_documentation_app():
    bundle = (ROOT / "assets/bundle.js").read_text(encoding="utf-8")
    function_names = re.findall(r"dacfuncs\.datePicker\.(\w+)\s*=", DATE_JS)

    assert function_names
    for function_name in function_names:
        assert f"dacfuncs.datePicker.{function_name} = function" in bundle


def test_date_picker_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-entry/date-picker.md").read_text(encoding="utf-8")

    for demo in DEMOS:
        assert f"<!-- demo:{demo.id} -->" in markdown
    assert "<!-- i18n:document.date-picker.block-1 -->" in markdown
    assert "<!-- i18n:document.date-picker.block-2 -->" in markdown
    assert "<!-- api:DatePicker,DateRangePicker -->" in markdown


def test_date_picker_runtime_converts_json_dates_and_reports_open_state():
    single_source = (ROOT / "src/components/fragments/DatePicker.tsx").read_text(encoding="utf-8")
    range_source = (ROOT / "src/components/fragments/async/dataEntry/DateRangePicker.tsx").read_text(encoding="utf-8")
    normalizer_source = (ROOT / "src/components/fragments/DatePickerShared.ts").read_text(encoding="utf-8")

    assert "normalizeDatePickerProps" in single_source
    assert "onOpenChange={(open) => setProps?.({ open })}" in single_source
    assert "normalizeDatePickerProps" in range_source
    assert "onOpenChange={(open) => setProps?.({ open })}" in range_source
    assert '"minDate", "maxDate", "defaultValue", "defaultPickerValue", "pickerValue"' in normalizer_source
    assert '"defaultOpenValue" in normalized.showTime' in normalizer_source
    assert "normalized.presets.map" in normalizer_source
    assert "renderDashSlotAtPath(item.label" in normalizer_source
    assert "presets[].label" in dac.DatePicker._children_props
    assert "presets[].label" in dac.DateRangePicker._children_props


def test_date_picker_presets_support_python_dates_and_component_labels():
    preset_demo = next(demo for demo in DEMOS if demo.id == "date-picker-presets")
    single_picker, range_picker, timed_range_picker = preset_demo.layout().children
    today = date.today()

    assert single_picker.presets[0]["value"] == today - timedelta(days=1)
    assert [preset["value"] for preset in range_picker.presets] == [
        [today - timedelta(days=7), today],
        [today - timedelta(days=14), today],
        [today - timedelta(days=30), today],
        [today - timedelta(days=90), today],
    ]
    assert isinstance(timed_range_picker.presets[0]["label"], html.Span)
    assert all(isinstance(value, datetime) for value in timed_range_picker.presets[0]["value"])
    assert timed_range_picker.showTime is True
    assert timed_range_picker.format == "YYYY/MM/DD HH:mm:ss"
    assert preset_demo.javascript_source == ""
    assert "date.today()" in preset_demo.python_source
    assert "2026-" not in preset_demo.python_source
