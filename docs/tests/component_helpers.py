"""Inspect Dash's dynamic properties without assuming Python instance fields."""

from typing import Any

from dash.development.base_component import Component


def component_props(component: object) -> dict[str, Any]:
    assert isinstance(component, Component), f"Expected a Dash component, got {type(component).__name__}"
    return component.to_plotly_json()["props"]


def set_component_props(component: object, **values: Any) -> None:
    assert isinstance(component, Component)
    for name, value in values.items():
        assert name in component._prop_names, f"Unknown component property: {name}"
        setattr(component, name, value)
