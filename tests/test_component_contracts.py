import inspect
from pathlib import Path
from typing import Literal, get_args, get_origin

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


def test_config_provider_theme_supports_dash_persistence():
    signature = inspect.signature(dac.ConfigProvider.__init__)
    parameters = signature.parameters

    assert {"persistence", "persisted_props", "persistence_type"} <= parameters.keys()
    assert {
        "componentDisabled",
        "componentSize",
        "csp",
        "direction",
        "getPopupContainer",
        "getTargetContainer",
        "iconPrefixCls",
        "locale",
        "popupMatchSelectWidth",
        "popupOverflow",
        "prefixCls",
        "renderEmpty",
        "theme",
        "variant",
        "virtual",
        "warning",
        "wave",
    } <= parameters.keys()
    assert {"style", "className", "classNames", "styles", "rootClassName", "autoFocus"}.isdisjoint(parameters)
    assert "mode" not in str(parameters["theme"].annotation)

    props = dac.ConfigProvider(
        "Content",
        id="theme-provider",
        theme={
            "algorithm": ["dark", "compact"],
            "components": {"Button": {"algorithm": True}},
            "cssVar": {"prefix": "demo", "key": "theme-provider"},
            "hashed": False,
            "inherit": True,
            "token": {"colorPrimary": "#1677ff"},
            "zeroRuntime": False,
        },
        componentSize="medium",
        csp={"nonce": "test-nonce"},
        list={"itemPadding": "8px"},
        popupMatchSelectWidth=False,
        warning={"strict": False},
        persistence=True,
        persisted_props=["theme"],
        persistence_type="local",
    ).to_plotly_json()["props"]

    assert props["theme"]["algorithm"] == ["dark", "compact"]
    assert props["theme"]["cssVar"] == {"prefix": "demo", "key": "theme-provider"}
    assert props["componentSize"] == "medium"
    assert props["list"] == {"itemPadding": "8px"}
    assert props["popupMatchSelectWidth"] is False
    assert props["persistence"] is True
    assert props["persisted_props"] == ["theme"]
    assert props["persistence_type"] == "local"

    deprecated_size = dac.ConfigProvider("Content", componentSize="middle").to_plotly_json()["props"]
    assert deprecated_size["componentSize"] == "middle"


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


def test_divider_python_api_matches_ant_design_and_serializes_semantic_props():
    signature = inspect.signature(dac.Divider.__init__)
    parameters = signature.parameters

    title_placement = next(
        argument
        for argument in get_args(parameters["titlePlacement"].annotation)
        if get_origin(argument) is Literal
    )
    assert set(get_args(title_placement)) == {"center", "end", "start"}
    assert "Literal['small', 'medium', 'large']" in str(parameters["size"].annotation)

    props = dac.Divider(
        "Section",
        orientation="horizontal",
        titlePlacement="start",
        size="medium",
        variant="dotted",
        plain=True,
        classNames={"function": "divider.classNames"},
        styles={"content": {"margin": 0}},
    ).to_plotly_json()["props"]

    assert props["titlePlacement"] == "start"
    assert props["size"] == "medium"
    assert props["variant"] == "dotted"
    assert props["classNames"] == {"function": "divider.classNames"}
    assert props["styles"] == {"content": {"margin": 0}}


def test_flex_python_api_matches_ant_design_and_serializes_css_values():
    signature = inspect.signature(dac.Flex.__init__)
    parameters = signature.parameters

    assert "str" in str(parameters["gap"].annotation)
    assert "Literal['horizontal', 'vertical']" in str(parameters["orientation"].annotation)

    props = dac.Flex(
        ["One", "Two"],
        orientation="vertical",
        wrap="wrap-reverse",
        justify="space-evenly",
        align="flex-end",
        flex="1 1 auto",
        gap="2rem",
        component="section",
    ).to_plotly_json()["props"]

    assert props["orientation"] == "vertical"
    assert props["wrap"] == "wrap-reverse"
    assert props["justify"] == "space-evenly"
    assert props["gap"] == "2rem"
    assert props["component"] == "section"


def test_grid_python_api_matches_ant_design_and_serializes_responsive_values():
    row_signature = inspect.signature(dac.Row.__init__)
    col_signature = inspect.signature(dac.Col.__init__)

    assert "str" in str(row_signature.parameters["gutter"].annotation)
    assert "Dict" in str(row_signature.parameters["align"].annotation)
    assert "Dict" in str(col_signature.parameters["xxxl"].annotation)

    row_props = dac.Row(
        [
            dac.Col(
                "Responsive",
                span=6,
                xs={"span": 24, "order": 2},
                md={"span": 12, "offset": 6},
                xxxl={"span": 4, "flex": "20%"},
            )
        ],
        gutter=["2rem", {"xs": 8, "md": 24}],
        align={"xs": "top", "md": "middle"},
        justify={"xs": "start", "lg": "space-between"},
        wrap=False,
    ).to_plotly_json()["props"]

    assert row_props["gutter"] == ["2rem", {"xs": 8, "md": 24}]
    assert row_props["align"] == {"xs": "top", "md": "middle"}
    assert row_props["justify"] == {"xs": "start", "lg": "space-between"}
    column_props = row_props["children"][0].to_plotly_json()["props"]
    assert column_props["span"] == 6
    assert column_props["md"] == {"span": 12, "offset": 6}
    assert column_props["xxxl"] == {"span": 4, "flex": "20%"}

    empty_column_props = dac.Col("No forced span").to_plotly_json()["props"]
    assert "span" not in empty_column_props
