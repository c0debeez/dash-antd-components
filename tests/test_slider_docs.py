from __future__ import annotations

import inspect
from pathlib import Path

from dash.development.base_component import Component

import dash_antd_components as dac
from docs.examples.data_entry.slider import DEMOS, SLIDER_JS

ROOT = Path(__file__).resolve().parents[1]


def test_slider_page_covers_official_examples():
    demo_ids = {demo.id for demo in DEMOS}

    assert len(DEMOS) == 14
    assert {
        "slider-basic",
        "slider-input-number",
        "slider-icon",
        "slider-tooltip-formatter",
        "slider-event",
        "slider-mark",
        "slider-vertical",
        "slider-show-tooltip",
        "slider-reverse",
        "slider-draggable-track",
        "slider-multiple",
        "slider-editable",
        "slider-disabled-handles",
        "slider-style-class",
    } == demo_ids


def test_slider_examples_use_supported_dash_components():
    for demo in DEMOS:
        layout = demo.layout()
        assert isinstance(layout, Component)


def test_slider_named_functions_are_owned_by_the_page_namespace():
    assert "dacfuncs.slider.percentFormatter =" in SLIDER_JS
    assert "dacfuncs.slider.verticalStyles =" in SLIDER_JS


def test_slider_markdown_renders_every_registered_demo():
    markdown = (ROOT / "docs/data-entry/slider.md").read_text(encoding="utf-8")

    for demo in DEMOS:
        assert f"<!-- demo:{demo.id} -->" in markdown
    assert "<!-- i18n:document.slider.block-1 -->" in markdown
    assert "<!-- i18n:document.slider.block-2 -->" in markdown
    assert "<!-- api:Slider -->" in markdown


def test_slider_runtime_distinguishes_change_and_change_complete():
    source = (ROOT / "src/components/fragments/Slider.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps" in source
    assert "normalizeMarks" in source
    assert "setProps?.({ value: nextValue, n_changes: changesRef.current })" in source
    assert "completeValue: nextValue" in source
    assert "n_change_completes: completesRef.current" in source


def test_slider_disabled_supports_component_and_per_handle_values():
    props_source = (ROOT / "src/props/antd.ts").read_text(encoding="utf-8")
    disabled_annotation = str(inspect.signature(dac.Slider.__init__).parameters["disabled"].annotation)
    assert "disabled?: boolean | Array<boolean>;" in props_source
    assert "bool" in disabled_annotation
    assert "Sequence[bool]" in disabled_annotation
