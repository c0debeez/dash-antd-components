import json
import os
import time

from dash import Dash, Input, Output, State, ctx, dcc, html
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


def test_button_running_outputs_provide_auto_loading_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            ant.Button("Button", id="auto-loading-button", type="primary"),
            html.Div(id="auto-loading-result"),
        ]
    )

    @app.callback(
        Output("auto-loading-result", "children"),
        Input("auto-loading-button", "n_clicks"),
        running=[
            (Output("auto-loading-button", "loading"), True, False),
            (Output("auto-loading-button", "children"), "Loading", "Button"),
        ],
        prevent_initial_call=True,
    )
    def run_task(n_clicks):
        time.sleep(0.4)
        return f"Completed {n_clicks}"

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#auto-loading-button", timeout=30)
    button.click()
    dash_duo.wait_for_text_to_equal("#auto-loading-button", "Loading")
    assert "ant-btn-loading" in button.get_attribute("class")

    dash_duo.wait_for_text_to_equal("#auto-loading-result", "Completed 1")
    dash_duo.wait_for_text_to_equal("#auto-loading-button", "Button")
    assert "ant-btn-loading" not in button.get_attribute("class")
    assert_no_browser_errors(dash_duo)


def test_float_button_group_reports_controlled_open_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="float-button-test-location"),
            ant.FloatButtonGroup(
                [
                    ant.FloatButton(icon=ant.Icon(icon="QuestionOutlined")),
                    ant.FloatButton(icon=ant.Icon(icon="SettingOutlined")),
                ],
                id="float-button-open-group",
                trigger="click",
                open=False,
                type="primary",
                style={"position": "absolute", "right": 24, "bottom": 24},
            ),
            html.Div(id="float-button-open-output"),
        ],
        style={"position": "relative", "height": 240},
    )

    @app.callback(
        Output("float-button-open-output", "children"),
        Input("float-button-test-location", "pathname"),
        Input("float-button-open-group", "open"),
    )
    def show_open_state(_pathname, is_open):
        return f"open: {bool(is_open)}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")
    trigger = dash_duo.wait_for_element("#float-button-open-group", timeout=30)
    group = trigger.find_element(By.XPATH, "..")
    trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    dash_duo.find_element("#float-button-open-group").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")
    assert_no_browser_errors(dash_duo)


def test_navigation_items_use_dash_client_side_routing(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="navigation-location", refresh="callback-nav"),
            ant.Menu(
                id="navigation-menu",
                mode="horizontal",
                items=[
                    {
                        "key": "menu-link",
                        "label": "Menu destination",
                        "href": "/menu-destination",
                    }
                ],
            ),
            ant.Breadcrumb(
                id="navigation-breadcrumb",
                items=[
                    {
                        "key": "breadcrumb-link",
                        "title": "Breadcrumb destination",
                        "href": "/breadcrumb-destination",
                    }
                ],
            ),
            ant.Dropdown(
                ant.Button("Dropdown navigation", id="navigation-dropdown-trigger"),
                menu={
                    "items": [
                        {
                            "key": "dropdown-link",
                            "label": "Dropdown destination",
                            "href": "/dropdown-destination",
                        }
                    ]
                },
                trigger=["click"],
            ),
            html.Div(id="navigation-pathname"),
        ]
    )

    @app.callback(Output("navigation-pathname", "children"), Input("navigation-location", "pathname"))
    def show_pathname(pathname):
        return pathname

    dash_duo.start_server(app)
    dash_duo.driver.execute_script("window.__dashNavigationMarker = 'mounted';")

    dash_duo.find_element("#navigation-menu .ant-menu-item").click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/menu-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"

    dash_duo.find_element("#navigation-breadcrumb a").click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/breadcrumb-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"

    dash_duo.find_element("#navigation-dropdown-trigger").click()
    dropdown_link = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item")
                if element.is_displayed()
            ),
            False,
        )
    )
    dropdown_link.click()
    dash_duo.wait_for_text_to_equal("#navigation-pathname", "/dropdown-destination")
    assert dash_duo.driver.execute_script("return window.__dashNavigationMarker") == "mounted"
    assert_no_browser_errors(dash_duo)


def test_react_runtime_overlays_slider_and_carousel(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            ant.Select(
                id="react-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                style={"width": 200},
            ),
            ant.DatePicker(id="react-date", style={"width": 200}),
            ant.Slider(id="react-slider", value=20, style={"width": 240}),
            ant.Carousel(
                [html.Div("First slide"), html.Div("Second slide")],
                id="react-carousel",
                arrows=True,
                style={"width": 320},
            ),
            html.Pre(id="react-slider-state"),
        ]
    )

    @app.callback(Output("react-slider-state", "children"), Input("react-slider", "value"))
    def show_slider_value(value):
        return str(value)

    dash_duo.start_server(app)
    expected_react_version = os.environ.get("REACT_VERSION", "19.2.4")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.execute_script("return window.React && window.React.version") == expected_react_version,
    )

    select = dash_duo.wait_for_element("#react-select", timeout=10)
    select.click()
    select_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-dropdown")
                if element.is_displayed()
            ),
            False,
        ),
    )
    select_geometry = dash_duo.driver.execute_script(
        """
        const trigger = arguments[0].getBoundingClientRect();
        const popup = arguments[1].getBoundingClientRect();
        return {
            trigger: {top: trigger.top, left: trigger.left, right: trigger.right},
            popup: {top: popup.top, left: popup.left, right: popup.right, width: popup.width},
        };
        """,
        select,
        select_popup,
    )
    assert select_geometry["popup"]["width"] > 0
    assert select_geometry["popup"]["top"] >= select_geometry["trigger"]["top"]
    assert select_geometry["popup"]["left"] < select_geometry["trigger"]["right"]
    assert select_geometry["popup"]["right"] > select_geometry["trigger"]["left"]

    dash_duo.find_elements(".ant-select-item-option")[1].click()
    date_picker = dash_duo.find_element("#react-date")
    date_picker.click()
    date_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown")
                if element.is_displayed()
            ),
            False,
        ),
    )
    date_geometry = dash_duo.driver.execute_script(
        """
        const trigger = arguments[0].getBoundingClientRect();
        const popup = arguments[1].getBoundingClientRect();
        return {
            trigger: {top: trigger.top, left: trigger.left, right: trigger.right},
            popup: {top: popup.top, left: popup.left, right: popup.right, width: popup.width},
        };
        """,
        date_picker,
        date_popup,
    )
    assert date_geometry["popup"]["width"] > 0
    assert date_geometry["popup"]["top"] >= date_geometry["trigger"]["top"]
    assert date_geometry["popup"]["left"] < date_geometry["trigger"]["right"]
    assert date_geometry["popup"]["right"] > date_geometry["trigger"]["left"]

    slider_handle = dash_duo.find_element("#react-slider .ant-slider-handle")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(slider_handle, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: float(dash_duo.find_element("#react-slider-state").text) > 20,
    )

    dash_duo.find_element("#react-carousel .slick-next").click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: "Second slide" in dash_duo.find_element("#react-carousel .slick-current").text,
    )
    assert_no_browser_errors(dash_duo)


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
        Input("feedback-modal", "n_confirms"),
        Input("feedback-drawer", "n_closes"),
        State("feedback-modal", "open"),
        State("feedback-drawer", "open"),
        prevent_initial_call=True,
    )
    def control_overlays(_modal_clicks, _drawer_clicks, _confirms, _closes, modal_open, drawer_open):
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
        Input("feedback-modal", "n_confirms"),
        Input("feedback-drawer", "n_closes"),
        Input("feedback-popconfirm", "n_confirms"),
    )
    def show_feedback_state(modal_confirms, closes, popconfirm_confirms):
        return json.dumps(
            {
                "modalConfirms": modal_confirms,
                "closes": closes,
                "popconfirmConfirms": popconfirm_confirms,
            },
            sort_keys=True,
        )

    dash_duo.start_server(app)
    dash_duo.find_element("#open-modal").click()
    dash_duo.wait_for_text_to_equal(".ant-modal-title", "Modal title")
    dash_duo.find_element(".ant-modal .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"modalConfirms": 1')

    dash_duo.find_element("#open-drawer").click()
    dash_duo.wait_for_text_to_equal(".ant-drawer-title", "Drawer title")
    drawer_close = dash_duo.find_element(".ant-drawer-close")
    dash_duo.driver.execute_script("arguments[0].click()", drawer_close)
    dash_duo.wait_for_contains_text("#feedback-state", '"closes": 1')

    dash_duo.find_element("#popconfirm-trigger").click()
    dash_duo.wait_for_text_to_equal(".ant-popconfirm-title", "Confirm deletion?")
    dash_duo.find_element(".ant-popconfirm .ant-btn-primary").click()
    dash_duo.wait_for_contains_text("#feedback-state", '"popconfirmConfirms": 1')
    assert_no_browser_errors(dash_duo)


def test_event_source_fast_stream_and_top_progress(dash_duo):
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
            ant.TopProgress(id="progress", spinning=False),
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


def test_top_progress_tracks_wrapped_callback_and_renders_visible_top_bar(dash_duo):
    app = Dash(__name__)
    app.layout = ant.TopProgress(
        [
            ant.Button("Load data", id="load-data"),
            html.Div(id="loaded-data"),
        ],
        id="top-progress",
        color="#ff4d4f",
        height=3,
        showSpinner=False,
    )

    @app.callback(Output("loaded-data", "children"), Input("load-data", "n_clicks"), prevent_initial_call=True)
    def load_data(_clicks):
        time.sleep(0.6)
        return "Loaded"

    dash_duo.start_server(app)
    dash_duo.find_element("#load-data").click()
    bar = dash_duo.wait_for_element("#nprogress .bar", timeout=5)

    bar_style = dash_duo.driver.execute_script(
        """
        const bar = arguments[0];
        const style = window.getComputedStyle(bar);
        const rect = bar.getBoundingClientRect();
        return {
            position: style.position,
            top: rect.top,
            height: rect.height,
            width: rect.width,
            backgroundColor: style.backgroundColor,
            opacity: Number(style.opacity),
        };
        """,
        bar,
    )
    assert bar_style["position"] == "fixed"
    assert abs(bar_style["top"]) < 1
    assert bar_style["height"] == 3
    assert bar_style["width"] > 0
    assert bar_style["backgroundColor"] == "rgb(255, 77, 79)"
    assert bar_style["opacity"] > 0

    dash_duo.wait_for_text_to_equal("#loaded-data", "Loaded", timeout=5)
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: not driver.find_elements(By.ID, "nprogress"))
    assert_no_browser_errors(dash_duo)
