"""Ant Design 6.7.3 regressions across the Dash boundary."""

from dash import Dash

import dash_antd_components as dac


def test_listy_forwards_native_attributes_to_root(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Listy(
        id="projects",
        rowKey="key",
        items=[{"key": "one", "children": "Project One"}],
        **{"aria-label": "Projects", "data-testid": "project-list"},
    )
    dash_duo.start_server(app)
    root = dash_duo.wait_for_element("#projects")
    assert root.get_attribute("aria-label") == "Projects"
    assert root.get_attribute("data-testid") == "project-list"
    assert dash_duo.get_logs() == []
