import pytest
from dash import Dash, Input, Output, html, remount

import dash_antd_components as dac


def container_layout(container, value="initial"):
    content = [dac.Input(id="async-input", value=value), html.Pre(id="async-result")]
    if container == "Collapse":
        return dac.Collapse(
            items=[{"key": "one", "label": "Panel", "children": html.Div(content), "forceRender": True}],
            activeKey=["one"],
        )
    return getattr(dac, container)(content)


@pytest.mark.parametrize("container", ["Flex", "BorderBeam", "Ribbon", "Card", "Form", "Collapse"])
@pytest.mark.parametrize("mode", ["clientside", "server"])
def test_lazy_container_preserves_initial_and_subsequent_callbacks(dash_duo, container, mode):
    app = Dash(__name__)
    calls = []
    app.layout = html.Div([html.Button("Replace", id="replace-container"), html.Div(container_layout(container), id="container")])
    if mode == "clientside":
        app.clientside_callback("value => value", Output("async-result", "children"), Input("async-input", "value"))
    else:

        @app.callback(Output("async-result", "children"), Input("async-input", "value"))
        def echo(value):
            calls.append(value)
            return value

    @app.callback(Output("container", "children"), Input("replace-container", "n_clicks"), prevent_initial_call=True)
    def replace_container(_):
        return container_layout(container, "replacement")

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#async-result", "initial")
    dash_duo.find_element("#async-input").send_keys(" changed")
    dash_duo.wait_for_text_to_equal("#async-result", "initial changed")
    dash_duo.find_element("#replace-container").click()
    dash_duo.wait_for_text_to_equal("#async-result", "replacement")
    dash_duo.find_element("#async-input").send_keys(" changed")
    dash_duo.wait_for_text_to_equal("#async-result", "replacement changed")
    assert dash_duo.get_logs() == []
    if mode == "server":
        assert calls.count("initial") == 1


def test_lazy_container_preserves_reconciliation_and_explicit_remount(dash_duo):
    def details():
        return html.Details([html.Summary("Open"), html.P("Content")], id="details", open=False)

    app = Dash(__name__)
    app.layout = html.Div([html.Button("Update", id="update"), html.Pre(id="updated"), dac.Card(details(), id="card")])

    @app.callback(
        Output("card", "children"), Output("updated", "children"), Input("update", "n_clicks"), prevent_initial_call=True
    )
    def update(n_clicks):
        child = details()
        return (remount(child) if n_clicks == 2 else child), str(n_clicks)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#details summary").click()
    assert dash_duo.driver.execute_script("return document.getElementById('details').open")
    dash_duo.find_element("#update").click()
    dash_duo.wait_for_text_to_equal("#updated", "1")
    assert dash_duo.driver.execute_script("return document.getElementById('details').open")
    dash_duo.find_element("#update").click()
    dash_duo.wait_for_text_to_equal("#updated", "2")
    assert not dash_duo.driver.execute_script("return document.getElementById('details').open")
    assert dash_duo.get_logs() == []
