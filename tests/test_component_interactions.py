import json
import time

from dash import Dash, Input, Output, State, ctx, html
from flask import Response
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as ant

from .component_cases import ASSETS_FOLDER


def assert_no_browser_errors(dash_duo):
    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_data_entry_components_emit_callback_values(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            ant.Input(id="entry-input", value=""),
            ant.InputNumber(id="entry-number", value=1),
            ant.Checkbox("Accept", id="entry-checkbox", checked=False),
            ant.RadioGroup(
                id="entry-radio",
                options=[{"label": "Alpha", "value": "alpha"}, {"label": "Beta", "value": "beta"}],
                value="alpha",
            ),
            ant.Segmented(id="entry-segmented", options=["One", "Two"], value="One"),
            ant.Select(
                id="entry-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                value="one",
                style={"width": 180},
            ),
            ant.Switch(id="entry-switch", checked=False),
            ant.Slider(id="entry-slider", value=20, style={"width": 240}),
            ant.Button("Submit", id="entry-button"),
            html.Pre(id="entry-state"),
        ]
    )

    @app.callback(
        Output("entry-state", "children"),
        Input("entry-input", "value"),
        Input("entry-number", "value"),
        Input("entry-checkbox", "checked"),
        Input("entry-radio", "value"),
        Input("entry-segmented", "value"),
        Input("entry-select", "value"),
        Input("entry-switch", "checked"),
        Input("entry-slider", "value"),
        Input("entry-button", "n_clicks"),
    )
    def show_entry_state(text, number, checked, radio, segmented, selected, switched, slider, clicks):
        return json.dumps(
            {
                "text": text,
                "number": number,
                "checked": checked,
                "radio": radio,
                "segmented": segmented,
                "selected": selected,
                "switched": switched,
                "slider": slider,
                "clicks": clicks,
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#entry-state", '"text": ""')

    text_input = dash_duo.find_element("#entry-input")
    text_input.send_keys("Dash")
    dash_duo.wait_for_contains_text("#entry-state", '"text": "Dash"')

    number_input = dash_duo.find_element("#entry-number")
    number_input.send_keys(Keys.CONTROL, "a")
    number_input.send_keys("7")
    number_input.send_keys(Keys.ENTER)
    dash_duo.wait_for_contains_text("#entry-state", '"number": 7')

    dash_duo.find_element("#entry-checkbox").click()
    dash_duo.wait_for_contains_text("#entry-state", '"checked": true')

    dash_duo.find_elements("#entry-radio .ant-radio-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"radio": "beta"')

    dash_duo.find_elements("#entry-segmented .ant-segmented-item")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"segmented": "Two"')

    dash_duo.find_element("#entry-select").click()
    dash_duo.find_elements(".ant-select-item-option")[1].click()
    dash_duo.wait_for_contains_text("#entry-state", '"selected": "two"')

    dash_duo.find_element("#entry-switch").click()
    dash_duo.wait_for_contains_text("#entry-state", '"switched": true')

    slider_handle = dash_duo.find_element("#entry-slider .ant-slider-handle")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(slider_handle, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: json.loads(dash_duo.find_element("#entry-state").text)["slider"] > 20,
    )

    dash_duo.find_element("#entry-button").click()
    dash_duo.wait_for_contains_text("#entry-state", '"clicks": 1')
    assert_no_browser_errors(dash_duo)


def test_navigation_and_data_display_callbacks(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            ant.Menu(
                id="nav-menu",
                mode="horizontal",
                selectedKeys=["one"],
                items=[{"key": "one", "label": "One"}, {"key": "two", "label": "Two"}],
            ),
            ant.Pagination(id="nav-pagination", current=1, total=50),
            ant.Steps(
                id="nav-steps",
                current=0,
                clickable=True,
                items=[{"title": "One"}, {"title": "Two"}],
            ),
            ant.Tabs(
                id="nav-tabs",
                activeKey="one",
                items=[
                    {"key": "one", "label": "One", "children": "First"},
                    {"key": "two", "label": "Two", "children": "Second"},
                ],
            ),
            ant.Collapse(
                id="nav-collapse",
                activeKey=[],
                items=[{"key": "one", "label": "Panel", "children": "Panel content"}],
            ),
            ant.Table(
                id="display-table",
                columns=[{"title": "Name", "dataIndex": "name"}],
                dataSource=[{"key": "one", "name": "Dash"}],
                rowSelection={},
                selectedRowKeys=[],
                pagination=False,
            ),
            ant.Tree(
                id="display-tree",
                treeData=[{"key": "one", "title": "Node one"}],
                selectedKeys=[],
            ),
            ant.CheckableTag("Tag", id="display-tag", checked=False),
            html.Pre(id="navigation-state"),
        ]
    )

    @app.callback(
        Output("navigation-state", "children"),
        Input("nav-menu", "selectedKeys"),
        Input("nav-pagination", "current"),
        Input("nav-steps", "current"),
        Input("nav-tabs", "activeKey"),
        Input("nav-collapse", "activeKey"),
        Input("display-table", "selectedRowKeys"),
        Input("display-tree", "selectedKeys"),
        Input("display-tag", "checked"),
    )
    def show_navigation_state(menu, page, step, tab, collapse, rows, nodes, tag):
        return json.dumps(
            {
                "menu": menu,
                "page": page,
                "step": step,
                "tab": tab,
                "collapse": collapse,
                "rows": rows,
                "nodes": nodes,
                "tag": tag,
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#navigation-state", '"page": 1')

    dash_duo.find_elements("#nav-menu .ant-menu-item")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"menu": ["two"]')

    dash_duo.find_element(".ant-pagination-item-2").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"page": 2')

    dash_duo.find_elements("#nav-steps .ant-steps-item")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"step": 1')

    dash_duo.find_elements("#nav-tabs .ant-tabs-tab")[1].click()
    dash_duo.wait_for_contains_text("#navigation-state", '"tab": "two"')

    dash_duo.find_element(".ant-collapse-header").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"collapse": ["one"]')

    dash_duo.find_element("#display-table .ant-table-row .ant-checkbox-input").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"rows": ["one"]')

    dash_duo.find_element(".ant-tree-node-content-wrapper").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"nodes": ["one"]')

    dash_duo.find_element("#display-tag").click()
    dash_duo.wait_for_contains_text("#navigation-state", '"tag": true')
    assert_no_browser_errors(dash_duo)


def test_feedback_component_callbacks(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            ant.Button("Open modal", id="open-modal"),
            ant.Button("Open drawer", id="open-drawer"),
            ant.Popconfirm(
                ant.Button("Delete", id="popconfirm-trigger"),
                id="feedback-popconfirm",
                title="Confirm deletion?",
                okText="Confirm",
                open=False,
            ),
            ant.Modal("Modal body", id="feedback-modal", title="Modal title", open=False),
            ant.Drawer("Drawer body", id="feedback-drawer", title="Drawer title", open=False),
            html.Pre(id="feedback-state"),
        ]
    )

    @app.callback(
        Output("feedback-modal", "open"),
        Output("feedback-drawer", "open"),
        Input("open-modal", "n_clicks"),
        Input("open-drawer", "n_clicks"),
        Input("feedback-modal", "n_oks"),
        Input("feedback-drawer", "n_closes"),
        State("feedback-modal", "open"),
        State("feedback-drawer", "open"),
        prevent_initial_call=True,
    )
    def control_overlays(_modal_clicks, _drawer_clicks, _oks, _closes, modal_open, drawer_open):
        if ctx.triggered_id == "open-modal":
            return True, drawer_open
        if ctx.triggered_id == "open-drawer":
            return modal_open, True
        if ctx.triggered_id == "feedback-modal":
            return False, drawer_open
        if ctx.triggered_id == "feedback-drawer":
            return modal_open, False
        return modal_open, drawer_open

    @app.callback(
        Output("feedback-state", "children"),
        Input("feedback-modal", "n_oks"),
        Input("feedback-drawer", "n_closes"),
        Input("feedback-popconfirm", "n_confirms"),
    )
    def show_feedback_state(oks, closes, confirms):
        return json.dumps({"oks": oks, "closes": closes, "confirms": confirms}, sort_keys=True)

    dash_duo.start_server(app)
    dash_duo.find_element("#open-modal").click()
    dash_duo.wait_for_text_to_equal(".ant-modal-title", "Modal title")
    dash_duo.find_element(".ant-modal .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"oks": 1')

    dash_duo.find_element("#open-drawer").click()
    dash_duo.wait_for_text_to_equal(".ant-drawer-title", "Drawer title")
    dash_duo.find_element(".ant-drawer-close").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"closes": 1')

    dash_duo.find_element("#popconfirm-trigger").click()
    dash_duo.wait_for_text_to_equal(".ant-popconfirm-title", "Confirm deletion?")
    dash_duo.find_element(".ant-popconfirm .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"confirms": 1')
    assert_no_browser_errors(dash_duo)


def test_event_source_fast_stream_and_nprogress(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)

    @app.server.route("/test-fast-events")
    def test_fast_events():
        payload = "".join(f"id: {index}\ndata: token-{index}\n\n" for index in range(5))
        return Response(payload, mimetype="text/event-stream")

    app.layout = html.Div(
        [
            ant.EventSource(
                id="stream",
                url="/test-fast-events",
                immediate=False,
                operation=None,
                streamDataThrottle=5,
            ),
            ant.Button("Start stream", id="start-stream"),
            ant.Button("Start progress", id="start-progress"),
            ant.NProgress(id="progress", spinning=False),
            html.Pre(id="stream-state"),
        ]
    )

    @app.callback(
        Output("stream", "operation"),
        Input("start-stream", "n_clicks"),
        prevent_initial_call=True,
    )
    def start_stream(_clicks):
        return "open"

    @app.callback(
        Output("progress", "spinning"),
        Input("start-progress", "n_clicks"),
        State("progress", "spinning"),
        prevent_initial_call=True,
    )
    def toggle_progress(_clicks, spinning):
        return not spinning

    @app.callback(
        Output("stream-state", "children"),
        Input("stream", "streamData"),
        Input("stream", "n_messages"),
        Input("progress", "spinning"),
    )
    def show_stream_state(stream_data, messages, spinning):
        return json.dumps({"data": stream_data, "messages": messages, "spinning": spinning}, sort_keys=True)

    dash_duo.start_server(app)
    dash_duo.find_element("#start-stream").click()
    dash_duo.wait_for_contains_text("#stream-state", '"messages": 5', timeout=10)
    dash_duo.wait_for_contains_text(
        "#stream-state",
        '"data": "token-0token-1token-2token-3token-4"',
        timeout=10,
    )

    dash_duo.find_element("#start-progress").click()
    dash_duo.wait_for_element("#nprogress")
    dash_duo.wait_for_contains_text("#stream-state", '"spinning": true')
    dash_duo.find_element("#start-progress").click()
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: not driver.find_elements(By.ID, "nprogress"))
    dash_duo.wait_for_contains_text("#stream-state", '"spinning": false')
    assert_no_browser_errors(dash_duo)
