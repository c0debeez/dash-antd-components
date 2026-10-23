import copy
import json
from pathlib import Path

import pytest
from dash import html

import dash_antd_components as dac
import dash_prop_typing


@pytest.mark.parametrize("component", [dac.FloatButton, dac.FloatButtonGroup, dac.BackTop])
def test_float_button_tooltip_metadata_and_serialization(component):
    metadata = json.loads(Path(dac.__file__).with_name("metadata.json").read_text())
    definition = next(value for value in metadata.values() if value["displayName"] == component.__name__)
    variants = {item["name"] for item in definition["props"]["tooltip"]["type"]["value"]}
    assert "node" in variants
    assert variants & {"object", "objectOf", "shape", "exact"}
    tooltip = {"title": html.Span("Documents"), "placement": "left", "color": "#1677ff"}
    assert component(tooltip=tooltip).to_plotly_json()["props"]["tooltip"] == tooltip
    assert "tooltip" in component._children_props


def test_float_button_typing_restores_omitted_tooltip_variants_once():
    metadata = {"name": "union", "value": [{"name": "string"}, {"name": "bool"}]}
    annotation = dash_prop_typing.float_button_tooltip_prop(metadata, "FloatButton", "tooltip")
    assert "ComponentType" in annotation
    assert "typing.Dict" in annotation
    restored = copy.deepcopy(metadata)
    dash_prop_typing.float_button_tooltip_prop(metadata, "FloatButton", "tooltip")
    assert metadata == restored
    assert {item["name"] for item in metadata["value"]} == {"string", "bool", "node", "object"}
