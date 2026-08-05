import json
from pathlib import Path

from dash import Dash, html

import dash_antd_components as dac
from docs.i18n import COMPONENT_API_DESCRIPTIONS, component_api_description
from docs.persistence import PERSISTED_PROPS_BY_COMPONENT

ROOT = Path(__file__).resolve().parents[1]
API_PATH = ROOT / "docs" / "_generated" / "api.json"


def _generated_components():
    return json.loads(API_PATH.read_text(encoding="utf-8"))["components"]


def test_persistence_defaults_cover_every_generated_component():
    components = _generated_components()
    persistence_components = {
        name
        for name, component in components.items()
        if any(prop["property"] == "persisted_props" for prop in component["props"])
    }

    assert set(PERSISTED_PROPS_BY_COMPONENT) == persistence_components

    for component_name, persisted_props in PERSISTED_PROPS_BY_COMPONENT.items():
        rows = {row["property"]: row for row in components[component_name]["props"]}
        descriptions = COMPONENT_API_DESCRIPTIONS[component_name]
        assert set(persisted_props) <= set(rows), component_name
        assert {"persistence", "persisted_props", "persistence_type"} <= set(descriptions)
        assert rows["persisted_props"]["effective_default"] == repr(list(persisted_props))
        assert rows["persistence_type"]["effective_default"] == "'local'"


def test_persisted_props_descriptions_are_component_specific():
    components = _generated_components()

    for component_name, persisted_props in PERSISTED_PROPS_BY_COMPONENT.items():
        fallback = next(row["description"] for row in components[component_name]["props"] if row["property"] == "persisted_props")
        chinese = component_api_description(component_name, "persisted_props", fallback, "zh-cn")
        english = component_api_description(component_name, "persisted_props", fallback, "en-us")

        for prop in persisted_props:
            assert prop in chinese
            assert prop in english
        assert "默认为" in chinese
        assert "Defaults to" in english


def test_persistence_type_description_and_runtime_default_are_local(dash_duo):
    assert "默认为 local" in component_api_description("Input", "persistence_type", "", "zh-cn")
    assert "Defaults to local" in component_api_description("Input", "persistence_type", "", "en-us")

    app = Dash(__name__)
    app.layout = html.Div(dac.Input())
    dash_duo.start_server(app)
    dash_duo.wait_for_element(".ant-input", timeout=30)

    runtime_defaults = dash_duo.driver.execute_script(
        """
        const names = arguments[0];
        return Object.fromEntries(names.map((name) => [
            name,
            window.dash_antd_components[name].dashPersistence
        ]));
        """,
        list(PERSISTED_PROPS_BY_COMPONENT),
    )

    assert runtime_defaults == {
        component_name: {
            "persisted_props": list(persisted_props),
            "persistence_type": "local",
        }
        for component_name, persisted_props in PERSISTED_PROPS_BY_COMPONENT.items()
    }
    assert dash_duo.get_logs() == []
