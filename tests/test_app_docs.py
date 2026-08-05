from pathlib import Path

from dash import Dash, html

import dash_antd_components as dac
from docs.examples.other.app import DEMOS
from docs.examples.other.app import register_callbacks as register_app_callbacks
from docs.examples.spec import FUNCTION_REFERENCE, JAVASCRIPT_ASSIGNMENT

ROOT = Path(__file__).resolve().parents[1]


def test_app_markdown_tracks_official_examples_and_dash_config():
    markdown = (ROOT / "docs/other/app.md").read_text(encoding="utf-8")
    expected_ids = [
        "app-basic",
        "app-hooks-config",
        "app-config-provider-order",
        "app-nested",
        "app-dash-config",
    ]

    assert [demo.id for demo in DEMOS] == expected_ids
    assert [f"<!-- demo:{demo_id} -->" for demo_id in expected_ids] == [
        line.strip() for line in markdown.splitlines() if line.strip().startswith("<!-- demo:")
    ]
    assert "<!-- i18n:document.app.block-1 -->" in markdown
    assert "<!-- i18n:document.app.block-2 -->" in markdown
    assert "<!-- api:App -->" in markdown


def test_app_examples_cover_official_context_and_configuration_guidance():
    by_id = {demo.id: demo for demo in DEMOS}

    for demo in DEMOS:
        demo.layout()

    assert "dac.Message" in by_id["app-basic"].python_source
    assert "dac.Notification" in by_id["app-basic"].python_source
    assert "dac.Modal" in by_id["app-basic"].python_source
    assert 'message={"maxCount": 1}' in by_id["app-hooks-config"].python_source
    assert 'notification={"placement": "bottomLeft"}' in by_id["app-hooks-config"].python_source
    assert "dac.ConfigProvider(" in by_id["app-config-provider-order"].python_source
    assert by_id["app-config-provider-order"].python_source.index("dac.ConfigProvider(") < by_id[
        "app-config-provider-order"
    ].python_source.index("dac.App(")
    assert by_id["app-nested"].python_source.count("dac.App(") == 2


def test_app_dash_callbacks_expose_feedback_and_configuration_state():
    by_id = {demo.id: demo for demo in DEMOS}
    basic_callback = by_id["app-basic"].python_callback
    config_callback = by_id["app-dash-config"].python_callback

    assert 'Input("app-basic-modal-output", "n_confirms")' in basic_callback
    assert 'Input("app-basic-modal-output", "n_cancels")' in basic_callback
    assert 'Output("app-dash-provider", "message")' in config_callback
    assert 'Output("app-dash-provider", "notification")' in config_callback
    assert 'Output("app-dash-state", "children")' in config_callback


def test_app_function_sources_are_complete_and_focused():
    for demo in DEMOS:
        references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(demo.javascript_source)}
        assert definitions == references, demo.id


def test_app_segmented_controls_keep_intrinsic_width():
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


def test_app_fragment_and_core_follow_existing_component_conventions():
    fragment = (ROOT / "src/components/fragments/App.tsx").read_text(encoding="utf-8")
    core = (ROOT / "src/components/core/other/App.tsx").read_text(encoding="utf-8")

    assert "resolveAntdProps(props" in fragment
    assert "renderDashSlot(children)" in fragment
    assert "data-dash-is-loading" in fragment
    assert "AppComponent" in core


def test_app_callbacks_register_without_duplicate_outputs():
    app = Dash(__name__)
    app.layout = html.Div()

    register_app_callbacks(app)

    assert len(app.callback_map) == 3
