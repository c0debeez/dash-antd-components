import pytest
from dash import html

from .component_helpers import component_props, set_component_props


def test_component_props_preserves_nested_component_slots():
    child = html.Span("value")
    assert component_props(html.Div(child))["children"] is child


def test_component_inspection_rejects_missing_nodes_and_unknown_writes():
    with pytest.raises(AssertionError, match="Expected a Dash component"):
        component_props(None)
    with pytest.raises(AssertionError, match="Unknown component property"):
        set_component_props(html.Div(), nonexistent=True)
    component = html.Div()
    set_component_props(component, id="updated")
    assert component_props(component)["id"] == "updated"
