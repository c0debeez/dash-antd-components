from dash import Dash, Input, Output, html

import dash_antd_components as dac


def test_icon_cursor_is_owned_by_its_interactive_container(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Icon(id="standalone-icon", icon="smile-outlined"),
            dac.Button(
                id="icon-button",
                type="text",
                icon=dac.Icon(id="nested-icon", icon="menu-fold-outlined"),
            ),
            html.Div(id="standalone-clicks"),
            html.Div(id="button-clicks"),
        ]
    )

    @app.callback(Output("standalone-clicks", "children"), Input("standalone-icon", "n_clicks"))
    def show_standalone_clicks(n_clicks):
        return str(n_clicks or 0)

    @app.callback(Output("button-clicks", "children"), Input("icon-button", "n_clicks"))
    def show_button_clicks(n_clicks):
        return str(n_clicks or 0)

    dash_duo.start_server(app)
    standalone = dash_duo.wait_for_element("#standalone-icon.anticon-smile", timeout=30)
    nested = dash_duo.wait_for_element("#nested-icon.anticon-menu-fold", timeout=30)
    button = dash_duo.wait_for_element("#icon-button", timeout=30)

    assert standalone.value_of_css_property("cursor") == "auto"
    assert button.value_of_css_property("cursor") == "pointer"
    assert nested.value_of_css_property("cursor") == "pointer"

    standalone.click()
    dash_duo.wait_for_text_to_equal("#standalone-clicks", "1")
    button.click()
    dash_duo.wait_for_text_to_equal("#button-clicks", "1")
    assert dash_duo.get_logs() == []
