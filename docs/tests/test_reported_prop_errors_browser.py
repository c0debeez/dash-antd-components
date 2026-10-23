"""Keep development prop checking enabled for the reported JSON configurations."""

from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from src.layouts.data_display.tooltip.layout import dash_state

import dash_antd_components as dac


def test_reported_json_props_render_without_validation_errors(dash_duo):
    app = Dash(__name__)
    app.enable_dev_tools(dev_tools_props_check=True)
    app.layout = html.Div(
        [
            dac.Text("I am ellipsis now!", ellipsis={"tooltip": {"title": "I am ellipsis now!", "placement": "top"}}),
            dac.Breadcrumb(
                items=[{"title": "Home"}, {"title": "Menu", "menu": {"items": [{"key": "one", "label": dac.Text("One")}]}}]
            ),
            dac.Dropdown(
                dac.Button("Menu", id="reported-menu"),
                menu={"items": [{"key": "one", "label": "One", "icon": dac.Icon(icon="close-outlined")}]},
                trigger=["click"],
            ),
            dac.SearchInput(enterButton=True),
            dac.Slider(range=True, value=[10, 30, 60], disabled=[False, False, False]),
            dac.Tree(checkable=True, treeData=[{"key": "one", "title": "One"}]),
            dac.Drawer(
                id="reported-drawer",
                closable={"placement": "end", "closeIcon": dac.Icon(icon="close-outlined")},
                mask={"enabled": True, "blur": True},
                open=False,
            ),
            dac.Button("Open drawer", id="reported-open-drawer"),
            dac.Progress(percent=50, size=[300, 20], strokeColor={"0%": "#108ee9", "100%": "#87d068"}),
            dac.BorderBeam(
                html.Div("Gradient"), color=[{"color": "#1677ff", "percent": 0}, {"color": "#95de64", "percent": 100}]
            ),
            dac.Chart(
                id="reported-chart",
                options={"type": "interval", "data": [{"category": "A", "value": 1}], "encode": {"x": "category", "y": "value"}},
                export={"format": "png"},
                style={"height": 240},
            ),
            dac.Infographic(
                options="infographic list-row-simple-horizontal\ndata\n  items\n    - label A\n      desc First",
                export={"format": "png", "filename": "openai-infographic"},
                style={"height": 240},
            ),
            dac.AudioPlayer(
                playlist=[
                    {"id": "one", "src": "data:audio/wav;base64,UklGRiQAAABXQVZFZm10IBAAAAABAAEAQB8AAEAfAAABAAgAZGF0YQAAAAA="}
                ],
                events={"play": True, "pause": True, "ended": True, "trackchange": True, "timeupdate": {"throttle": 1000}},
            ),
            dac.CheckableTagGroup(
                multiple=True, value=["text", "annotations", "forms"], options=["text", "annotations", "forms"]
            ),
            dash_state(),
        ]
    )

    @app.callback(
        Output("tooltip-state", "open"), Output("tooltip-state-output", "code"), Input("tooltip-state-switch", "checked")
    )
    def update_tooltip(opened):
        return opened, f"open={opened!r}"

    @app.callback(Output("reported-drawer", "open"), Input("reported-open-drawer", "n_clicks"), prevent_initial_call=True)
    def open_drawer(clicks):
        return bool(clicks)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#reported-chart canvas", timeout=40)
    dash_duo.wait_for_element("#tooltip-state-output", timeout=20)
    dash_duo.driver.execute_script("document.querySelector('#tooltip-state-switch').click()")
    dash_duo.driver.execute_script("document.querySelector('.ant-collapse-header').click()")
    dash_duo.wait_for_contains_text("#tooltip-state-output", "open=True", timeout=15)
    menu = dash_duo.find_element("#reported-menu")
    ActionChains(dash_duo.driver).move_to_element(menu).click().perform()
    dash_duo.wait_for_contains_text(".ant-dropdown", "One", timeout=10)
    menu.click()
    dash_duo.find_element(".ant-tree-checkbox").click()
    dash_duo.find_element(".ant-input-search input").send_keys("query")
    dash_duo.find_element(".ant-input-search button").click()
    dash_duo.find_element("#reported-open-drawer").click()
    dash_duo.wait_for_element(".ant-drawer-open", timeout=10)
    dash_duo.find_element(".ant-drawer-close").click()
    assert dash_duo.driver.find_elements("css selector", ".dash-error-card") == []
    assert dash_duo.get_logs() == []
