import time

import pytest
from dash import Dash, Input, Output, html

import dash_antd_components as ant

from .component_cases import ASSETS_FOLDER, component_id, make_case

COMPONENT_NAMES = list(ant.__all__)
COMPONENT_GROUPS = [COMPONENT_NAMES[index : index + 12] for index in range(0, len(COMPONENT_NAMES), 12)]


@pytest.mark.parametrize("component_names", COMPONENT_GROUPS, ids=lambda names: f"{names[0]}-{names[-1]}")
def test_all_components_render_and_participate_in_callbacks(dash_duo, component_names):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [html.Div(make_case(name), id=f"host-{name.lower()}", className="component-host") for name in component_names]
        + [html.Div(id="all-components-callback")],
        id="component-gallery",
    )

    callback_inputs = [Input(component_id(name), "hidden") for name in component_names]

    @app.callback(Output("all-components-callback", "children"), callback_inputs)
    def confirm_callback_values(*values):
        return str(sum(value is True for value in values))

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#all-components-callback", "0", timeout=30)

    for name in component_names:
        assert dash_duo.find_element(f"#host-{name.lower()}") is not None

    dash_duo.driver.execute_script(
        """
        const names = arguments[0];
        names.forEach((name) => {
            window.dash_clientside.set_props(`component-${name.toLowerCase()}`, {hidden: true});
        });
        """,
        component_names,
    )
    dash_duo.wait_for_text_to_equal("#all-components-callback", str(len(component_names)), timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    assert browser_logs == [], "all exported components should render without browser errors"
