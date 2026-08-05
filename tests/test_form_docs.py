from __future__ import annotations

import re
from pathlib import Path

from dash import Dash

import dash_antd_components as dac
from docs.documents import localize_markdown
from docs.examples.data_entry import form
from docs.i18n import localize_component

ROOT = Path(__file__).parents[1]
FUNCTION_REFERENCE = re.compile(r'"function": "([^"]+)"')


def test_form_page_covers_official_dash_adaptations():
    demo_ids = {demo.id for demo in form.DEMOS}
    markdown = (ROOT / "docs/data-entry/form.md").read_text()

    assert {
        "form-basic",
        "form-layout",
        "form-mixed-layout",
        "form-disabled",
        "form-variant",
        "form-required-mark",
        "form-size",
        "form-label-wrap",
        "form-validation",
        "form-validate-messages",
        "form-dependencies",
        "form-normalize",
        "form-status",
        "form-list",
        "form-error-list",
        "form-provider",
        "form-inline-login",
        "form-style-class",
    } <= demo_ids
    for demo_id in demo_ids:
        assert f"<!-- demo:{demo_id} -->" in markdown

    localized = localize_markdown(markdown, "zh-cn")
    assert "FormInstance" in localized
    assert "FormProvider" in localized
    assert "n_finish_failed" in localized


def test_form_examples_expose_dash_state_and_function_references():
    demos = {demo.id: demo for demo in form.DEMOS}

    basic_source = demos["form-basic"].python_source
    assert 'Input("form-basic", "n_submits")' in basic_source
    assert 'State("form-basic", "values")' in basic_source
    assert 'State("form-basic", "errorFields")' in basic_source

    list_source = demos["form-list"].python_source
    list_javascript = demos["form-list"].javascript_source
    assert "FormList" not in list_source
    assert 'id="form-passenger-add"' in list_source
    assert 'Input("form-passenger-add", "n_clicks")' in list_source
    assert 'Input({"type": "form-passenger-remove", "index": ALL}, "n_clicks")' in list_source
    assert 'State("form-passenger-ids", "data")' in list_source
    assert "ctx.triggered_id" in list_source
    assert "renderPassengerList" not in list_source
    assert list_javascript == ""

    dependencies_javascript = demos["form-dependencies"].javascript_source
    normalize_javascript = demos["form-normalize"].javascript_source
    assert "dacfuncs.form.confirmPasswordRule" in dependencies_javascript
    assert "dacfuncs.form.upperCase" not in dependencies_javascript
    assert "dacfuncs.form.upperCase" in normalize_javascript
    assert "dacfuncs.form.confirmPasswordRule" not in normalize_javascript

    provider_source = demos["form-provider"].python_source
    assert 'Input("form-provider-demo", "n_form_changes")' in provider_source
    assert 'State("form-provider-demo", "finishedValues")' in provider_source


def test_form_function_references_are_defined_by_each_example():
    referenced = set()
    for demo in form.DEMOS:
        references = set(FUNCTION_REFERENCE.findall(demo.python_source))
        referenced.update(references)
        for reference in references:
            assert f"dacfuncs.{reference} = function" in demo.javascript_source

    assert referenced == {
        "form.confirmPasswordRule",
        "form.upperCase",
    }


def test_dynamic_form_items_use_dash_callbacks(dash_duo):
    demo = next(demo for demo in form.DEMOS if demo.id == "form-list")
    app = Dash(__name__, suppress_callback_exceptions=True)
    app.layout = dac.App(demo.layout(), component=False)
    form.register_callbacks(app)

    dash_duo.start_server(app)
    assert len(dash_duo.find_elements('[id*="form-passenger-remove"]')) == 1
    assert dash_duo.find_element("#form-passenger-submit").get_attribute("disabled") == "true"

    dash_duo.find_element("#form-passenger-add").click()
    dash_duo.wait_for_element('[id*="form-passenger-remove"][id*="1"]', timeout=30)
    assert len(dash_duo.find_elements('[id*="form-passenger-remove"]')) == 2
    assert dash_duo.find_element("#form-passenger-errors").text == ""
    assert dash_duo.find_element("#form-passenger-submit").get_attribute("disabled") is None

    dash_duo.find_elements('[id*="form-passenger-remove"]')[0].click()
    dash_duo.wait_for_text_to_equal("#form-passenger-errors", "至少需要两位乘客", timeout=30)
    assert len(dash_duo.find_elements('[id*="form-passenger-remove"]')) == 1
    assert dash_duo.find_element("#form-passenger-submit").get_attribute("disabled") == "true"
    assert dash_duo.get_logs() == []


def test_form_layout_demo_matches_the_controlled_antd_structure():
    component = form.layout()
    props = component.to_plotly_json()["props"]
    layout_item = props["children"][0].to_plotly_json()["props"]
    radio_group = layout_item["children"].to_plotly_json()["props"]

    assert props["layout"] == "horizontal"
    assert props["initialValues"] == {"layout": "horizontal"}
    assert layout_item["name"] == "layout"
    assert radio_group["id"] == "form-layout-control"
    assert [button.to_plotly_json()["props"]["value"] for button in radio_group["children"]] == [
        "horizontal",
        "vertical",
        "inline",
    ]

    english_layout = localize_component(component, "en-us")
    english_item = english_layout.to_plotly_json()["props"]["children"][0]
    assert english_item.to_plotly_json()["props"]["label"] == "Form Layout"


def test_form_variant_segmented_control_keeps_intrinsic_width():
    segmented = form.variants().to_plotly_json()["props"]["children"][0]
    assert segmented.to_plotly_json()["props"]["style"]["width"] == "fit-content"


def test_form_demo_layouts_construct():
    for demo in form.DEMOS:
        assert demo.layout() is not None


def test_form_fragments_resolve_functions_and_sanitize_submit_payloads():
    form_source = (ROOT / "src/components/fragments/Form.tsx").read_text()
    item_source = (ROOT / "src/components/fragments/FormItem.tsx").read_text()
    list_source = (ROOT / "src/components/fragments/async/dataEntry/FormList.tsx").read_text()

    assert "resolveAntdProps" in form_source
    assert "sanitizeForDash(values)" in form_source
    assert "sanitizeForDash(info.errorFields || [])" in form_source
    assert "resolveAntdProps" in item_source
    assert "resolveAntdProps" in list_source


def test_layout_is_forwarded_to_antd_without_masonry_output_state():
    utils_source = (ROOT / "src/utils/antd.tsx").read_text()
    masonry_source = (ROOT / "src/components/fragments/Masonry.tsx").read_text()
    dash_only_props = utils_source.split("];", 1)[0]

    assert '"layout",' not in dash_only_props
    assert 'omit(["layout"], cleanAntdProps(' not in masonry_source
    assert "layout: nextLayout" not in masonry_source


def test_form_value_maps_accept_json_scalar_fields():
    props_source = (ROOT / "src/props/antd.ts").read_text()
    typing_source = (ROOT / "dash_prop_typing.py").read_text()
    proptypes_source = (ROOT / "dash_antd_components/proptypes.js").read_text()
    python_source = (ROOT / "dash_antd_components/Form.py").read_text()

    assert "initialValues?: Record<string, JSONValue>;" in props_source
    assert "values?: Record<string, JSONValue>;" in props_source
    assert '"initialValues": mapping_prop' in typing_source
    assert '"values": mapping_prop' in typing_source
    assert "initialValues:pt.objectOf(pt.any)" in proptypes_source
    assert "values:pt.objectOf(pt.any)" in proptypes_source
    assert "initialValues: typing.Optional[typing.Dict[str, typing.Any]]" in python_source
    assert "values: typing.Optional[typing.Dict[str, typing.Any]]" in python_source
