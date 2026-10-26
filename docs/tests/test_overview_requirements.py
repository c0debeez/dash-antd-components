import pytest
from dash.development.base_component import Component
from src.layouts.app.overview import overview

import dash_antd_components as dac

from .component_helpers import component_props


def components(value):
    if isinstance(value, Component):
        yield value
        yield from components(component_props(value))
    elif isinstance(value, dict):
        for child in value.values():
            yield from components(child)
    elif isinstance(value, (list, tuple)):
        for child in value:
            yield from components(child)


@pytest.mark.parametrize(
    ("locale", "title", "description"),
    [
        ("zh-cn", "运行要求", "需要 Python 3.10 或更高版本，以及 Dash 3.0.0 或更高版本。"),
        ("en-us", "Requirements", "Requires Python 3.10 or later and Dash 3.0.0 or later."),
    ],
)
def test_overview_displays_runtime_requirements_without_migration_notes(locale, title, description):
    rendered = list(components(overview(locale)))
    alert = next(item for item in rendered if isinstance(item, dac.Alert) and component_props(item).get("title") == title)
    assert component_props(alert)["description"] == description
    tags = [component_props(item).get("children") for item in rendered if isinstance(item, dac.Tag)]
    assert {"Python >= 3.10", "Dash >= 3.0.0"} <= {tag for tag in tags if isinstance(tag, str)}
    assert not any(isinstance(tag, str) and tag.startswith("React ") for tag in tags)
    assert "Python >= 3.9" not in tags
    assert "Dash >= 2.0.0" not in tags
