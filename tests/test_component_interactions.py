import json
import os
import time
from pathlib import Path

from dash import Dash, Input, Output, State, ctx, dcc, html, set_props
from flask import Response
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac

from .component_cases import ASSETS_FOLDER


def assert_no_browser_errors(dash_duo, ignored_network_hosts=()):
    time.sleep(0.2)
    logs = dash_duo.get_logs()
    if ignored_network_hosts:
        logs = [
            entry
            for entry in logs
            if not (entry.get("source") == "network" and any(host in entry.get("message", "") for host in ignored_network_hosts))
        ]
    assert logs == []


def test_config_provider_switches_builtin_locale_and_dayjs_calendar_data(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.RadioGroup(
                id="tested-locale-control",
                options=[
                    {"label": "Français", "value": "fr_FR"},
                    {"label": "日本語", "value": "ja_JP"},
                ],
                value="fr_FR",
            ),
            dac.ConfigProvider(
                [
                    dac.DatePicker(id="tested-locale-placeholder"),
                    dac.DatePicker(id="tested-locale-calendar", value="2026-07-29"),
                ],
                id="tested-locale-provider",
                locale="fr_FR",
            ),
        ]
    )

    @app.callback(
        Output("tested-locale-provider", "locale"),
        Input("tested-locale-control", "value"),
    )
    def change_locale(locale):
        return locale

    dash_duo.start_server(app)
    placeholder = dash_duo.wait_for_element("#tested-locale-placeholder")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: placeholder.get_attribute("placeholder") == "Sélectionner une date")
    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert sum("async-locale.js" in resource for resource in loaded_resources) == 1
    assert not any("async-locale-" in resource for resource in loaded_resources)
    assert not any("antd-locale-" in resource or "dayjs-locale-" in resource for resource in loaded_resources)

    dash_duo.driver.execute_script("window.dash_clientside.set_props('tested-locale-control', {value: 'ja_JP'});")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: placeholder.get_attribute("placeholder") == "日付を選択")

    dash_duo.find_element("#tested-locale-calendar").click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: "7月" in dash_duo.find_element(".ant-picker-header-view").text)
    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert sum("async-locale.js" in resource for resource in loaded_resources) == 1
    assert not any("async-locale-" in resource for resource in loaded_resources)
    assert_no_browser_errors(dash_duo)


def test_config_provider_accepts_json_serializable_custom_locale(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        dac.Empty(),
        locale={
            "locale": "cy",
            "Empty": {"description": "Dim data"},
        },
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text(".ant-empty-description", "Dim data")
    assert_no_browser_errors(dash_duo)


def test_global_on_error_displays_bounded_messages_through_fragment(dash_duo):
    max_count = 2

    def handle_error(error):
        set_props(
            "tested-error-messages",
            {
                "children": dac.Message(
                    content=str(error),
                    type="error",
                    duration=30,
                    maxCount=max_count,
                    messageKey=f"tested-error-{time.time_ns()}",
                    n_messages=1,
                )
            },
        )

    app = Dash(__name__, on_error=handle_error)
    app.layout = dac.App(
        [
            dac.Button("Raise error", id="tested-error-trigger"),
            html.Div("Ready", id="tested-error-output"),
            dac.Fragment(id="tested-error-messages"),
        ],
        component=False,
        message={"maxCount": max_count},
    )

    @app.callback(
        Output("tested-error-output", "children"),
        Input("tested-error-trigger", "n_clicks"),
        prevent_initial_call=True,
    )
    def raise_callback_error(n_clicks):
        raise RuntimeError(f"Callback failed {n_clicks}")

    dash_duo.start_server(app)
    trigger = dash_duo.wait_for_element("#tested-error-trigger")
    for click_count in range(1, 5):
        trigger.click()
        dash_duo.wait_for_contains_text(".ant-message", f"Callback failed {click_count}", timeout=10)

    assert dash_duo.find_element("#tested-error-output").text == "Ready"
    assert 1 <= len(dash_duo.find_elements(".ant-message-notice")) <= max_count
    assert_no_browser_errors(dash_duo)
















def test_layout_sider_reports_collapse_state_to_dash(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Layout(
        [
            dac.Sider(
                "Sider",
                id="tested-layout-sider",
                collapsible=True,
                collapsed=False,
            ),
            dac.Content(html.Div(id="tested-layout-sider-output")),
        ],
        hasSider=True,
    )

    @app.callback(
        Output("tested-layout-sider-output", "children"),
        Input("tested-layout-sider", "collapsed"),
        Input("tested-layout-sider", "collapseType"),
        Input("tested-layout-sider", "n_collapses"),
    )
    def show_collapse_state(collapsed, collapse_type, n_collapses):
        return f"{collapsed}:{collapse_type}:{n_collapses}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#tested-layout-sider-output", "False:None:None", timeout=30)
    dash_duo.find_element(".ant-layout-sider-trigger").click()
    dash_duo.wait_for_text_to_equal(
        "#tested-layout-sider-output",
        "True:clickTrigger:1",
        timeout=30,
    )

    assert "ant-layout-sider-collapsed" in dash_duo.find_element("#tested-layout-sider").get_attribute("class")
    assert_no_browser_errors(dash_duo)






























def test_button_running_outputs_provide_auto_loading_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button("Button", id="auto-loading-button", type="primary"),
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


def test_typography_edit_and_ellipsis_events_publish_dash_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Paragraph(
                "This is editable.",
                id="typography-edit-state",
                editable=True,
            ),
            html.Pre(id="typography-edit-output"),
            dac.Paragraph(
                "Ant Design typography " * 20,
                id="typography-ellipsis-state",
                ellipsis={"rows": 1, "expandable": "collapsible"},
                ellipsisExpanded=False,
                style={"width": 240},
            ),
            html.Pre(id="typography-ellipsis-output"),
        ]
    )

    @app.callback(
        Output("typography-edit-output", "children"),
        Input("typography-edit-state", "editableText"),
        prevent_initial_call=True,
    )
    def show_edited_text(value):
        return value

    @app.callback(
        Output("typography-ellipsis-output", "children"),
        Input("typography-ellipsis-state", "ellipsisExpanded"),
        prevent_initial_call=True,
    )
    def show_ellipsis_state(expanded):
        return json.dumps(expanded)

    dash_duo.start_server(app)
    dash_duo.find_element("#typography-edit-state .ant-typography-edit").click()
    editor = dash_duo.wait_for_element(".ant-typography-edit-content textarea")
    editor.send_keys(Keys.CONTROL, "a")
    editor.send_keys("Edited through Dash")
    editor.send_keys(Keys.ENTER)
    dash_duo.wait_for_text_to_equal("#typography-edit-output", "Edited through Dash")

    dash_duo.find_element("#typography-ellipsis-state .ant-typography-expand").click()
    dash_duo.wait_for_text_to_equal("#typography-ellipsis-output", "true")
    assert_no_browser_errors(dash_duo)














def test_dropdown_reports_open_click_and_selection_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Dropdown(
                dac.Button("Open menu", id="tested-dropdown-trigger"),
                id="tested-dropdown",
                menu={
                    "items": [
                        {"key": "1", "label": "First item"},
                        {"key": "2", "label": "Second item"},
                    ],
                    "selectable": True,
                },
                open=False,
                trigger=["click"],
            ),
            html.Div(id="tested-dropdown-output"),
        ]
    )

    @app.callback(
        Output("tested-dropdown-output", "children"),
        Input("tested-dropdown", "activeKey"),
        Input("tested-dropdown", "n_clicks"),
        Input("tested-dropdown", "selectedKeys"),
        Input("tested-dropdown", "n_selects"),
        Input("tested-dropdown", "open"),
        Input("tested-dropdown", "openChangeSource"),
    )
    def show_dropdown_state(active_key, clicks, selected_keys, selects, open_, source):
        return ":".join(
            [
                str(active_key),
                str(clicks),
                ",".join(selected_keys or []),
                str(selects),
                str(open_),
                str(source),
            ]
        )

    dash_duo.start_server(app)
    dash_duo.find_element("#tested-dropdown-trigger").click()
    menu_items = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: [item for item in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item") if item.is_displayed()]
    )
    menu_items[1].click()
    dash_duo.wait_for_text_to_equal("#tested-dropdown-output", "2:1:2:1:False:menu")
    assert_no_browser_errors(dash_duo)






















def test_button_on_click_rejects_prototype_paths_and_unsafe_options(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Button(
                "Inherited function",
                id="unsafe-function-button",
                onClick={"function": "inheritedClick"},
            ),
            dac.Button(
                "Unsafe options",
                id="unsafe-options-button",
                onClick={
                    "function": "security.capture",
                    "options": {"__proto__": {"polluted": True}},
                },
            ),
            dac.Button(
                "Registered function",
                id="safe-function-button",
                onClick={
                    "function": "security.safeCapture",
                    "options": {"source": "test"},
                },
            ),
            html.Pre(id="safe-click-count"),
        ]
    )

    @app.callback(
        Output("safe-click-count", "children"),
        Input("unsafe-function-button", "n_clicks"),
        Input("unsafe-options-button", "n_clicks"),
        Input("safe-function-button", "n_clicks"),
    )
    def show_clicks(inherited_clicks, options_clicks, safe_clicks):
        return f"{inherited_clicks or 0}:{options_clicks or 0}:{safe_clicks or 0}"

    dash_duo.start_server(app)
    dash_duo.driver.execute_script(
        """
        window.__unsafeFunctionCalled = false;
        window.__unsafeOptionsCalled = false;
        window.__safeFunctionCalled = false;
        Object.defineProperty(Object.prototype, "inheritedClick", {
            configurable: true,
            enumerable: false,
            value: function () { window.__unsafeFunctionCalled = true; }
        });
        window.dashAntdFunctions = window.dashAntdFunctions || {};
        window.dashAntdFunctions.security = {
            capture: function () { window.__unsafeOptionsCalled = true; },
            safeCapture: function (payload, options, context) {
                window.__safeFunctionCalled =
                    payload.id === "safe-function-button" &&
                    payload.n_clicks === 1 &&
                    options.source === "test" &&
                    context.component === "Button" &&
                    context.id === "safe-function-button";
            }
        };
        """
    )

    dash_duo.find_element("#unsafe-function-button").click()
    dash_duo.find_element("#unsafe-options-button").click()
    dash_duo.find_element("#safe-function-button").click()
    dash_duo.wait_for_text_to_equal("#safe-click-count", "1:1:1")

    assert dash_duo.driver.execute_script("return window.__unsafeFunctionCalled") is False
    assert dash_duo.driver.execute_script("return window.__unsafeOptionsCalled") is False
    assert dash_duo.driver.execute_script("return window.__safeFunctionCalled") is True
    dash_duo.driver.execute_script("delete Object.prototype.inheritedClick")


def test_float_button_group_reports_controlled_open_state(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="float-button-test-location"),
            dac.Switch(id="float-button-open-control", checked=True),
            html.Div("Outside", id="float-button-outside-target", style={"width": 120, "height": 80}),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="QuestionOutlined")),
                    dac.FloatButton(icon=dac.Icon(icon="SettingOutlined")),
                ],
                id="float-button-open-group",
                trigger="click",
                open=True,
                type="primary",
                style={"position": "absolute", "right": 24, "bottom": 24},
            ),
            dac.FloatButtonGroup(
                [
                    dac.FloatButton(icon=dac.Icon(icon="QuestionOutlined")),
                    dac.FloatButton(icon=dac.Icon(icon="SettingOutlined")),
                ],
                id="float-button-uncontrolled-group",
                trigger="click",
                style={"position": "absolute", "right": 88, "bottom": 24},
            ),
            html.Div(id="float-button-open-output"),
            html.Div(id="float-button-uncontrolled-output"),
        ],
        style={"position": "relative", "height": 240},
    )

    @app.callback(
        Output("float-button-open-group", "open"),
        Input("float-button-open-control", "checked"),
    )
    def control_open_state(checked):
        return checked

    @app.callback(
        Output("float-button-open-output", "children"),
        Input("float-button-test-location", "pathname"),
        Input("float-button-open-group", "open"),
    )
    def show_open_state(_pathname, is_open):
        return f"open: {bool(is_open)}"

    @app.callback(
        Output("float-button-uncontrolled-output", "children"),
        Input("float-button-test-location", "pathname"),
        Input("float-button-uncontrolled-group", "open"),
    )
    def show_uncontrolled_state(_pathname, is_open):
        return f"uncontrolled open: {bool(is_open)}"

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    trigger = dash_duo.wait_for_element("#float-button-open-group", timeout=30)
    group = trigger.find_element(By.XPATH, "..")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    dash_duo.find_element("#float-button-outside-target").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: True")
    assert len(group.find_elements(By.CSS_SELECTOR, ".ant-float-btn")) == 3

    dash_duo.find_element("#float-button-open-control").click()
    dash_duo.wait_for_text_to_equal("#float-button-open-output", "open: False")

    uncontrolled_trigger = dash_duo.find_element("#float-button-uncontrolled-group")
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: False")
    uncontrolled_trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: True")
    uncontrolled_trigger.click()
    dash_duo.wait_for_text_to_equal("#float-button-uncontrolled-output", "uncontrolled open: False")
    assert_no_browser_errors(dash_duo)


def test_float_button_debounces_rapid_clicks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.FloatButton(
                id="debounced-float-button",
                debounce=200,
                style={"position": "static"},
            ),
            html.Div(id="debounced-float-button-output"),
        ]
    )

    @app.callback(
        Output("debounced-float-button-output", "children"),
        Input("debounced-float-button", "n_clicks"),
    )
    def show_clicks(n_clicks):
        return str(n_clicks or 0)

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#debounced-float-button", timeout=30)
    dash_duo.driver.execute_script(
        "arguments[0].click(); arguments[0].click(); arguments[0].click();",
        button,
    )
    dash_duo.wait_for_text_to_equal("#debounced-float-button-output", "1")
    time.sleep(0.3)
    dash_duo.wait_for_text_to_equal("#debounced-float-button-output", "1")
    assert_no_browser_errors(dash_duo)


def test_navigation_items_use_dash_client_side_routing(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dcc.Location(id="navigation-location", refresh="callback-nav"),
            dac.Menu(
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
            dac.Breadcrumb(
                id="navigation-breadcrumb",
                items=[
                    {
                        "key": "breadcrumb-link",
                        "title": "Breadcrumb :page",
                        "href": "/breadcrumb-:page",
                    }
                ],
                params={"page": "destination"},
            ),
            dac.Dropdown(
                dac.Button("Dropdown navigation", id="navigation-dropdown-trigger"),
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
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item") if element.is_displayed()),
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
            dac.Select(
                id="react-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                style={"width": 200},
            ),
            dac.DatePicker(id="react-date", style={"width": 200}),
            dac.Slider(id="react-slider", value=20, style={"width": 240}),
            dac.Carousel(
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
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-dropdown") if element.is_displayed()),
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
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown") if element.is_displayed()),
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
            dac.Input(id="entry-input", value=""),
            dac.InputNumber(id="entry-number", value=1),
            dac.Checkbox("Accept", id="entry-checkbox", checked=False),
            dac.RadioGroup(
                id="entry-radio",
                options=[{"label": "Alpha", "value": "alpha"}, {"label": "Beta", "value": "beta"}],
                value="alpha",
            ),
            dac.Segmented(id="entry-segmented", options=["One", "Two"], value="One"),
            dac.Select(
                id="entry-select",
                options=[{"label": "One", "value": "one"}, {"label": "Two", "value": "two"}],
                value="one",
                style={"width": 180},
            ),
            dac.Switch(id="entry-switch", checked=False),
            dac.Slider(id="entry-slider", value=20, style={"width": 240}),
            dac.Button("Submit", id="entry-button"),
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


def test_checkbox_group_options_and_children_emit_array_values(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.CheckboxGroup(
                id="checkbox-options-group",
                options=["Apple", "Pear", "Orange"],
                value=["Apple"],
                n_changes=0,
            ),
            dac.CheckboxGroup(
                [
                    dac.Checkbox("A", value="A"),
                    dac.Checkbox("B", value="B"),
                    dac.Checkbox("C", value="C"),
                ],
                id="checkbox-children-group",
                value=[],
                n_changes=0,
            ),
            dac.Checkbox(
                "Semantic",
                id="checkbox-semantic-function",
                checked=True,
                classNames={"function": "checkbox.semanticClassNames"},
            ),
            html.Pre(id="checkbox-groups-state"),
        ]
    )

    @app.callback(
        Output("checkbox-groups-state", "children"),
        Input("checkbox-options-group", "value"),
        Input("checkbox-children-group", "value"),
    )
    def show_checkbox_groups(options_value, children_value):
        return json.dumps({"options": options_value, "children": children_value}, sort_keys=True)

    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"options": ["Apple"]')

    dash_duo.find_elements("#checkbox-options-group .ant-checkbox-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"options": ["Apple", "Pear"]')

    dash_duo.find_elements("#checkbox-children-group .ant-checkbox-wrapper")[1].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"children": ["B"]')

    dash_duo.find_elements("#checkbox-children-group .ant-checkbox-wrapper")[2].click()
    dash_duo.wait_for_contains_text("#checkbox-groups-state", '"children": ["B", "C"]')
    semantic_root = dash_duo.find_element("#checkbox-semantic-function").find_element(By.XPATH, "ancestor::label")
    assert "rounded-md" in semantic_root.get_attribute("class")
    assert_no_browser_errors(dash_duo)


def test_navigation_and_data_display_callbacks(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = html.Div(
        [
            dac.Menu(
                id="nav-menu",
                mode="horizontal",
                selectedKeys=["one"],
                items=[{"key": "one", "label": "One"}, {"key": "two", "label": "Two"}],
            ),
            dac.Pagination(id="nav-pagination", current=1, total=50),
            dac.Steps(
                id="nav-steps",
                current=0,
                clickable=True,
                items=[{"title": "One"}, {"title": "Two"}],
            ),
            dac.Tabs(
                id="nav-tabs",
                activeKey="one",
                items=[
                    {"key": "one", "label": "One", "children": "First"},
                    {"key": "two", "label": "Two", "children": "Second"},
                ],
            ),
            dac.Collapse(
                id="nav-collapse",
                activeKey=[],
                items=[{"key": "one", "label": "Panel", "children": "Panel content"}],
            ),
            dac.Table(
                id="display-table",
                columns=[{"title": "Name", "dataIndex": "name"}],
                dataSource=[{"key": "one", "name": "Dash"}],
                rowSelection={},
                selectedRowKeys=[],
                pagination=False,
            ),
            dac.Tree(
                id="display-tree",
                treeData=[{"key": "one", "title": "Node one"}],
                selectedKeys=[],
            ),
            dac.CheckableTag("Tag", id="display-tag", checked=False),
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

    table_checkbox = dash_duo.find_element("#display-table .ant-table-row .ant-checkbox-input")
    dash_duo.driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center', inline: 'nearest'});",
        table_checkbox,
    )
    table_checkbox.click()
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
            dac.Button("Open modal", id="open-modal"),
            dac.Button("Open drawer", id="open-drawer"),
            dac.Popconfirm(
                dac.Button("Delete", id="popconfirm-trigger"),
                id="feedback-popconfirm",
                title="Confirm deletion?",
                okText="Confirm",
                open=False,
            ),
            dac.Modal("Modal body", id="feedback-modal", title="Modal title", open=False),
            dac.Drawer("Drawer body", id="feedback-drawer", title="Drawer title", open=False),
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
            dac.EventSource(
                id="stream",
                url="/test-fast-events",
                immediate=False,
                operation=None,
                streamDataThrottle=5,
            ),
            dac.Button("Start stream", id="start-stream"),
            dac.Button("Start progress", id="start-progress"),
            dac.TopProgress(id="progress", spinning=False),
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
    app.layout = dac.TopProgress(
        [
            dac.Button("Load data", id="load-data"),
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
