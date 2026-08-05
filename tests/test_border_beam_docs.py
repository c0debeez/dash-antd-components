from pathlib import Path
import json

from dash import Dash, html

import dash_antd_components as dac
from docs.examples.other.border_beam import DEMOS, register_callbacks
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_border_beam_markdown_tracks_all_official_examples_and_dash_config():
    markdown = (ROOT / "docs/other/border-beam.md").read_text(encoding="utf-8")
    expected_ids = [
        "border-beam-basic",
        "border-beam-hover",
        "border-beam-custom-container",
        "border-beam-gradient",
        "border-beam-duration",
        "border-beam-size",
        "border-beam-line-width",
        "border-beam-dash-config",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.border-beam.block-1 -->" in markdown
    assert "<!-- i18n:document.border-beam.block-2 -->" in markdown
    assert "<!-- api:BorderBeam -->" in markdown


def test_border_beam_examples_match_the_installed_antd_public_api():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert 'className="opacity-0 transition-opacity group-hover:opacity-100"' in by_id["border-beam-hover"].python_source
    assert "outset=0" in by_id["border-beam-custom-container"].python_source
    assert '{"color": "#1677ff", "percent": 0}' in by_id["border-beam-gradient"].python_source
    assert "duration=3" in by_id["border-beam-duration"].python_source
    assert "size=160" in by_id["border-beam-size"].python_source
    assert "lineWidth=3" in by_id["border-beam-line-width"].python_source


def test_border_beam_gradient_color_is_preserved_in_dash_metadata():
    metadata = json.loads((ROOT / "dash_antd_components" / "metadata.json").read_text(encoding="utf-8"))
    component = next(value for value in metadata.values() if value.get("displayName") == "BorderBeam")
    color_type = component["props"]["color"]["type"]

    assert color_type["name"] == "union"
    assert {member["name"] for member in color_type["value"]} == {"string", "arrayOf"}


def test_border_beam_dash_callback_updates_only_public_configuration_props():
    callback = {demo.id: demo for demo in DEMOS}["border-beam-dash-config"].python_callback

    assert 'Output("border-beam-dash", "duration")' in callback
    assert 'Output("border-beam-dash", "size")' in callback
    assert 'Output("border-beam-dash", "color")' in callback
    assert 'Output("border-beam-state", "children")' in callback


def test_border_beam_function_sources_are_complete_and_focused():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_border_beam_segmented_controls_keep_intrinsic_width():
    for demo in DEMOS:
        layout = demo.layout()
        for component in [layout, *layout._traverse()]:
            is_segmented = isinstance(component, dac.Segmented)
            is_button_group = isinstance(component, dac.RadioGroup) and getattr(component, "optionType", None) == "button"
            if not (is_segmented or is_button_group):
                continue
            if is_segmented and getattr(component, "block", False):
                continue
            assert (getattr(component, "style", None) or {}).get("width") == "fit-content", demo.id


def test_border_beam_fragment_provides_a_ref_capable_positioned_host():
    fragment = (ROOT / "src/components/fragments/BorderBeam.tsx").read_text(encoding="utf-8")
    core = (ROOT / "src/components/core/other/BorderBeam.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props" in fragment
    assert "data-dac-border-beam-host" in fragment
    assert 'className="group"' in fragment
    assert 'style={{ position: "relative" }}' in fragment
    assert "renderDashSlot(children)" in fragment
    assert "BorderBeamComponent" in core


def test_border_beam_callback_registers():
    app = Dash(__name__)
    app.layout = html.Div()

    register_callbacks(app)

    assert len(app.callback_map) == 1
