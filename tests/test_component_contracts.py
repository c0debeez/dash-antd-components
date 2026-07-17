import pytest

import dash_antd_components as ant
from dash_antd_components import _imports_

from .component_cases import collect_component_types, make_case, make_target


@pytest.mark.parametrize("component_name", ant.__all__)
def test_component_serializes_and_is_covered(component_name):
    target = make_target(component_name)
    descriptor = target.to_plotly_json()

    assert descriptor["namespace"] == "dash_antd_components"
    assert descriptor["type"] == component_name
    assert component_name in collect_component_types(make_case(component_name))


def test_component_inventory_matches_generated_exports():
    assert len(ant.__all__) == len(set(ant.__all__))
    assert set(ant.__all__) == set(_imports_.__all__)
