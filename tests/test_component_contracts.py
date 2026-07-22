import inspect
from pathlib import Path

import pytest

import dash_antd_components as dac
from dash_antd_components import _imports_

from .component_cases import collect_component_types, make_case, make_target

DATE_PICKER_TYPES = ["date", "month", "week", "year", "quarter"]


@pytest.mark.parametrize("component_name", dac.__all__)
def test_component_serializes_and_is_covered(component_name):
    target = make_target(component_name)
    descriptor = target.to_plotly_json()

    assert descriptor["namespace"] == "dash_antd_components"
    assert descriptor["type"] == component_name
    assert component_name in collect_component_types(make_case(component_name))


def test_component_inventory_matches_generated_exports():
    assert len(dac.__all__) == len(set(dac.__all__))
    assert set(dac.__all__) == set(_imports_.__all__)


def test_javascript_bundle_externalizes_react_jsx_runtime():
    bundle = (Path(__file__).parents[1] / "dash_antd_components" / "dash_antd_components.js").read_text()

    assert "ReactJSXRuntime" in bundle
    assert "node_modules/react/cjs/react" not in bundle
    assert "node_modules/react-dom/cjs/react-dom-client" not in bundle


@pytest.mark.parametrize("picker", DATE_PICKER_TYPES)
def test_date_picker_modes_use_picker_prop(picker):
    single = dac.DatePicker(picker=picker).to_plotly_json()
    date_range = dac.DateRangePicker(picker=picker).to_plotly_json()

    assert single["props"]["picker"] == picker
    assert date_range["props"]["picker"] == picker


def test_button_api_props_serialize_without_wrapper_defaults():
    button = dac.Button(
        "Submit",
        autoInsertSpace=False,
        autoFocus=True,
        block=True,
        classNames={"root": "custom-root", "icon": "custom-icon"},
        color="geekblue",
        danger=True,
        disabled=True,
        ghost=True,
        href="/submit",
        htmlType="submit",
        icon=dac.Icon(icon="CheckOutlined"),
        iconPlacement="end",
        loading={"delay": 100, "icon": dac.Icon(icon="LoadingOutlined")},
        shape="round",
        size="medium",
        styles={"root": {"fontWeight": 600}},
        target="report-window",
        type="primary",
        variant="solid",
    ).to_plotly_json()["props"]

    assert button["size"] == "medium"
    assert button["shape"] == "round"
    assert button["color"] == "geekblue"
    assert button["variant"] == "solid"
    assert button["loading"]["delay"] == 100
    assert button["target"] == "report-window"

    provider = dac.ConfigProvider(
        dac.Button("Loading", loading=True),
        button={
            "autoInsertSpace": False,
            "shape": "round",
            "loadingIcon": dac.Icon(icon="SmileOutlined"),
        },
    ).to_plotly_json()["props"]
    assert provider["button"]["shape"] == "round"
    assert provider["button"]["loadingIcon"].to_plotly_json()["type"] == "Icon"


def test_sider_collapsed_state_supports_dash_persistence():
    parameters = set(inspect.signature(dac.Sider.__init__).parameters)
    assert {"persistence", "persisted_props", "persistence_type"} <= parameters

    props = dac.Sider(
        collapsed=False,
        persistence=True,
        persisted_props=["collapsed"],
        persistence_type="local",
    ).to_plotly_json()["props"]

    assert props["persistence"] is True
    assert props["persisted_props"] == ["collapsed"]
    assert props["persistence_type"] == "local"


def test_theme_token_supports_selective_token_keys():
    parameters = set(inspect.signature(dac.ThemeToken.__init__).parameters)
    assert "tokenKeys" in parameters

    props = dac.ThemeToken(tokenKeys=["colorPrimary", "colorBgContainer"]).to_plotly_json()["props"]
    assert props["tokenKeys"] == ["colorPrimary", "colorBgContainer"]


def test_button_python_signature_matches_documented_api():
    parameters = set(inspect.signature(dac.Button.__init__).parameters)
    documented = {
        "autoInsertSpace",
        "block",
        "classNames",
        "color",
        "danger",
        "disabled",
        "ghost",
        "href",
        "htmlType",
        "icon",
        "iconPlacement",
        "loading",
        "shape",
        "size",
        "styles",
        "target",
        "type",
        "variant",
    }
    form_only = {
        "form",
        "formAction",
        "formEncType",
        "formMethod",
        "formNoValidate",
        "formTarget",
        "name",
        "value",
    }

    assert documented <= parameters
    assert form_only.isdisjoint(parameters)
