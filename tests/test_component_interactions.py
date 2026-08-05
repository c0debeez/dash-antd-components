import json
import os
import time
from datetime import date, timedelta
from pathlib import Path

from dash import Dash, Input, Output, State, ctx, dcc, html, set_props
from flask import Response
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs import create_app as create_usage_app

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


def test_usage_missing_function_reference_uses_global_on_error_without_crashing(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        delete window.dashAntdFunctions.datePicker.disablePastDate;
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/date-picker"
        });
        """
    )

    dash_duo.wait_for_contains_text(
        ".ant-message",
        'Function reference "datePicker.disablePastDate"',
        timeout=30,
    )
    dash_duo.wait_for_contains_text("#usage-content", "DatePicker", timeout=30)
    assert dash_duo.find_element("#usage-content").is_displayed()
    assert_no_browser_errors(dash_duo)


def test_usage_date_picker_presets_support_python_dates_and_component_labels(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/date-picker"
        });
        """
    )

    card = dash_duo.wait_for_element("#date-picker-presets", timeout=30)
    range_picker = card.find_elements(By.CSS_SELECTOR, ".ant-picker")[1]
    range_picker.click()
    dash_duo.wait_for_contains_text(".ant-picker-presets", "最近 7 天", timeout=30)
    next(item for item in dash_duo.find_elements(".ant-picker-presets li") if item.text == "最近 7 天").click()

    today = date.today()
    expected = [
        (today - timedelta(days=7)).isoformat(),
        today.isoformat(),
    ]
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: [item.get_attribute("value") for item in range_picker.find_elements(By.CSS_SELECTOR, "input")] == expected
    )

    timed_range_picker = card.find_elements(By.CSS_SELECTOR, ".ant-picker")[2]
    timed_range_picker.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: any(
            item.is_displayed() and "现在 ~ 今日结束" in item.text for item in dash_duo.find_elements(".ant-picker-presets")
        )
    )
    assert_no_browser_errors(dash_duo)


def test_usage_time_picker_presets_support_python_times_and_component_labels(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/time-picker"
        });
        """
    )

    card = dash_duo.wait_for_element("#time-picker-presets", timeout=30)
    single_picker, range_picker = card.find_elements(By.CSS_SELECTOR, ".ant-picker")

    single_picker.click()
    dash_duo.wait_for_contains_text(".ant-picker-presets", "午休开始", timeout=30)
    next(item for item in dash_duo.find_elements(".ant-picker-presets li") if item.text == "午休开始").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: single_picker.find_element(By.CSS_SELECTOR, "input").get_attribute("value") == "12:00:00"
    )

    range_picker.click()
    range_presets = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: next(
            (item for item in dash_duo.find_elements(".ant-picker-presets") if item.is_displayed() and "工作时间" in item.text),
            None,
        )
    )
    assert range_presets.find_element(By.CSS_SELECTOR, ".font-medium").text == "工作时间"
    next(item for item in range_presets.find_elements(By.CSS_SELECTOR, "li") if item.text == "工作时间").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: (
            [item.get_attribute("value") for item in range_picker.find_elements(By.CSS_SELECTOR, "input")]
            == ["09:00:00", "18:00:00"]
        )
    )
    assert_no_browser_errors(dash_duo)


def test_usage_input_accepts_textarea_auto_size_objects_and_otp_separators(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/input"
        });
        """
    )

    auto_size_card = dash_duo.wait_for_element("#input-textarea-autosize", timeout=30)
    assert len(auto_size_card.find_elements(By.CSS_SELECTOR, "textarea")) == 3

    otp_card = dash_duo.wait_for_element("#input-otp", timeout=30)
    otp_groups = otp_card.find_elements(By.CSS_SELECTOR, ".ant-otp")
    component_separator = otp_groups[-2]
    function_separator = otp_groups[-1]

    assert {item.text for item in component_separator.find_elements(By.CSS_SELECTOR, ":scope > span") if item.text} == {"/"}
    assert {item.text for item in function_separator.find_elements(By.CSS_SELECTOR, ":scope > span") if item.text} == {"—"}
    assert_no_browser_errors(dash_duo)


def test_usage_slider_accepts_per_handle_disabled_values(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/slider"
        });
        """
    )

    card = dash_duo.wait_for_element("#slider-disabled-handles", timeout=30)
    assert len(card.find_elements(By.CSS_SELECTOR, ".ant-slider-handle")) == 3

    first_checkbox = dash_duo.wait_for_element("#slider-disabled-handles-control input[type='checkbox']", timeout=30)
    dash_duo.driver.execute_script("arguments[0].click();", first_checkbox)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.find_element("#slider-disabled-handles-control input[type='checkbox']").is_selected()
    )
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: len(dash_duo.find_elements("#slider-disabled-handles .ant-slider-handle")) == 3
    )
    assert_no_browser_errors(dash_duo)


def test_usage_form_submission_and_list_have_no_browser_errors(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-content", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-location", {
            pathname: "/components/form"
        });
        """
    )

    dash_duo.wait_for_element("#dynamic-form-item", timeout=30)
    dash_duo.wait_for_element("#form-list .ant-form-item", timeout=30)

    layout_form = dash_duo.find_element("#form-layout-demo")
    layout_control = layout_form.find_element(By.CSS_SELECTOR, ".ant-radio-group")
    assert "ant-form-horizontal" in layout_form.get_attribute("class")
    layout_buttons = {
        label.find_element(By.CSS_SELECTOR, "input").get_attribute("value"): label
        for label in layout_control.find_elements(By.CSS_SELECTOR, "label")
    }
    layout_buttons["vertical"].click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: "ant-form-vertical" in layout_form.get_attribute("class"))
    layout_buttons["inline"].click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: "ant-form-inline" in layout_form.get_attribute("class"))

    dynamic_form = dash_duo.find_element("#dynamic-form-item")
    add_button = next(
        button for button in dynamic_form.find_elements(By.CSS_SELECTOR, ".ant-btn") if button.text == "Add passenger"
    )
    assert "ant-btn-dashed" in add_button.get_attribute("class")
    add_button.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: len(dynamic_form.find_elements(By.CSS_SELECTOR, 'input[placeholder^="Passenger"]')) == 2
    )
    remove_button = next(button for button in dynamic_form.find_elements(By.CSS_SELECTOR, ".ant-btn") if button.text == "Remove")
    remove_button.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: len(dynamic_form.find_elements(By.CSS_SELECTOR, 'input[placeholder^="Passenger"]')) == 1
    )

    basic_form = dash_duo.find_element("#form-basic")
    basic_form.find_element(By.CSS_SELECTOR, 'input[type="text"]').send_keys("dash-user")
    basic_form.find_element(By.CSS_SELECTOR, 'input[type="password"]').send_keys("secret")
    basic_form.find_element(By.CSS_SELECTOR, 'button[type="submit"]').click()
    dash_duo.wait_for_contains_text("#form-basic-output", '"n_submits": 1', timeout=30)
    dash_duo.wait_for_contains_text("#form-basic-output", '"username": "dash-user"', timeout=30)
    assert_no_browser_errors(dash_duo)


def test_usage_list_clicks_use_the_default_n_clicks_value(dash_duo):
    app = create_usage_app()

    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/list")
    dash_duo.wait_for_element("#list-click-state", timeout=30)
    clickable_items = dash_duo.find_elements('[data-usage-demo-id="list-dash-state"] .ant-list-item')

    clickable_items[1].click()
    dash_duo.wait_for_contains_text("#list-click-state", "n_clicks=1", timeout=30)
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


def test_dnd_kit_reports_drag_end_without_dom_prop_warnings(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/dnd-kit")
    dash_duo.wait_for_contains_text("#usage-content", "拖动与放置", timeout=30)

    draggable = dash_duo.wait_for_element("#dnd-basic-card", timeout=30)
    droppable = dash_duo.wait_for_element("#dnd-basic-target", timeout=30)

    (
        ActionChains(dash_duo.driver)
        .move_to_element(draggable)
        .click_and_hold()
        .pause(0.2)
        .move_to_element(droppable)
        .pause(0.4)
        .release()
        .perform()
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.find_elements("#dnd-basic-target-content #dnd-basic-card"))

    assert not dash_duo.find_elements("#dnd-basic-source #dnd-basic-card")
    assert dash_duo.find_element("#dnd-basic-target-content #dnd-basic-card").text == "拖动我"

    draggable = dash_duo.find_element("#dnd-basic-target-content #dnd-basic-card")
    source = dash_duo.find_element("#dnd-basic-source")
    (
        ActionChains(dash_duo.driver)
        .move_to_element(draggable)
        .click_and_hold()
        .pause(0.2)
        .move_to_element(source)
        .pause(0.4)
        .release()
        .perform()
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.find_elements("#dnd-basic-source #dnd-basic-card"))

    assert not dash_duo.find_elements("#dnd-basic-target-content #dnd-basic-card")
    assert dash_duo.find_element("#dnd-basic-target-content").text == "放到这里"

    sortable_items = dash_duo.find_elements("#dnd-sortable-list [data-dnd-sortable]")
    assert len(sortable_items) == 5
    assert [item.text for item in sortable_items] == [str(item) for item in range(1, 6)]
    assert all(item.tag_name == "li" for item in sortable_items)

    handles = dash_duo.find_elements("#dnd-sortable-list [data-dnd-handle]")
    assert len(handles) == 5
    assert all(handle.tag_name == "button" for handle in handles)
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", handles[0])
    (
        ActionChains(dash_duo.driver)
        .move_to_element(handles[0])
        .click_and_hold()
        .pause(0.2)
        .move_by_offset(0, 80)
        .pause(0.4)
        .release()
        .perform()
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: [item.text for item in dash_duo.find_elements("#dnd-sortable-list [data-dnd-sortable]")][:2] == ["2", "1"]
    )
    assert '"type": "dragEnd"' in dash_duo.find_element("#dnd-sortable-event").text

    assert_no_browser_errors(dash_duo)


def test_upload_list_can_be_sorted_with_dnd_kit(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                window.__uploadConsoleErrors = [];
                const originalConsoleError = console.error;
                console.error = (...args) => {
                    window.__uploadConsoleErrors.push(args.map(String).join(" "));
                    originalConsoleError(...args);
                };
            """
        },
    )
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/upload")

    demo_selector = '[data-usage-demo-id="upload-sortable-list"]'
    dash_duo.wait_for_element(demo_selector, timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements(f"{demo_selector} [data-dnd-sortable]")) == 5)
    demo = dash_duo.find_element(demo_selector)
    sortable_items = demo.find_elements(By.CSS_SELECTOR, "[data-dnd-sortable]")
    assert [item.text for item in sortable_items] == [
        "image1.png",
        "image2.png",
        "image3.png",
        "image4.png",
        "image.png",
    ]

    handles = demo.find_elements(By.CSS_SELECTOR, "[data-dnd-handle]")
    assert len(handles) == 0

    original_window = dash_duo.driver.current_window_handle
    original_windows = set(dash_duo.driver.window_handles)
    sortable_items[0].find_element(By.CSS_SELECTOR, ".ant-upload-list-item-name").click()
    preview_window = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (handle for handle in driver.window_handles if handle not in original_windows),
            None,
        )
    )
    dash_duo.driver.switch_to.window(preview_window)
    assert dash_duo.driver.current_url.startswith("https://")
    dash_duo.driver.close()
    dash_duo.driver.switch_to.window(original_window)

    drag_source = sortable_items[0].find_element(By.CSS_SELECTOR, ".ant-upload-icon")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", drag_source)
    (
        ActionChains(dash_duo.driver)
        .move_to_element(drag_source)
        .click_and_hold()
        .pause(0.2)
        .move_by_offset(0, 20)
        .pause(0.1)
        .move_by_offset(0, 60)
        .pause(0.4)
        .release()
        .perform()
    )
    reordered = WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            names
            if len(names := [item.text for item in demo.find_elements(By.CSS_SELECTOR, "[data-dnd-sortable]") if item.text]) == 5
            and names[0] != "image1.png"
            else False
        )
    )
    assert reordered == [
        "image2.png",
        "image3.png",
        "image4.png",
        "image1.png",
        "image.png",
    ]
    console_errors = dash_duo.driver.execute_script("return window.__uploadConsoleErrors || [];")
    assert not any("key` is not a prop" in message for message in console_errors)

    assert_no_browser_errors(dash_duo)


def test_usage_language_switch_updates_all_document_chrome(dash_duo):
    def active_language_colors():
        return dash_duo.driver.execute_script(
            """
            const active = document.querySelector('#usage-language-trigger .btn-inner > span');
            const style = getComputedStyle(active);
            return [style.backgroundColor, style.color];
            """
        )

    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.execute_script("localStorage.removeItem('usage-preferences')")
    dash_duo.driver.refresh()

    dash_duo.wait_for_element("#usage-language-trigger .btn-inner", timeout=30)
    assert dash_duo.find_element("#usage-language-trigger").get_attribute("aria-label") == "中文 / English"
    assert [element.text for element in dash_duo.find_elements("#usage-language-trigger .btn-inner > span")] == [
        "中",
        "En",
    ]
    assert dash_duo.driver.execute_script(
        """
        const labels = document.querySelectorAll('#usage-language-trigger .btn-inner > span');
        return Number(getComputedStyle(labels[0]).zIndex) > Number(getComputedStyle(labels[1]).zIndex);
        """
    )
    assert active_language_colors() == ["rgb(0, 0, 0)", "rgb(255, 255, 255)"]
    dash_duo.driver.execute_script("document.documentElement.classList.add('dark')")
    assert active_language_colors() == ["rgb(255, 255, 255)", "rgb(0, 0, 0)"]
    dash_duo.driver.execute_script("document.documentElement.classList.remove('dark')")
    dash_duo.wait_for_contains_text("#usage-content", "运行要求")
    dash_duo.wait_for_contains_text("#usage-content", "pip install dash-ant-design")
    dash_duo.wait_for_contains_text("#usage-content", "最小应用")

    dash_duo.find_element("#usage-language-trigger").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.find_element("#usage-language-trigger").get_attribute("aria-label") == "English / 中文"
    )
    assert [element.text for element in dash_duo.find_elements("#usage-language-trigger .btn-inner > span")] == [
        "En",
        "中",
    ]
    assert dash_duo.driver.execute_script(
        """
        const labels = document.querySelectorAll('#usage-language-trigger .btn-inner > span');
        return Number(getComputedStyle(labels[0]).zIndex) > Number(getComputedStyle(labels[1]).zIndex);
        """
    )
    assert active_language_colors() == ["rgb(0, 0, 0)", "rgb(255, 255, 255)"]
    dash_duo.driver.execute_script("document.documentElement.classList.add('dark')")
    assert active_language_colors() == ["rgb(255, 255, 255)", "rgb(0, 0, 0)"]
    dash_duo.driver.execute_script("document.documentElement.classList.remove('dark')")
    dash_duo.wait_for_contains_text("#usage-content", "Requirements")
    dash_duo.wait_for_contains_text("#usage-content", "Minimal application")
    dash_duo.wait_for_contains_text("#usage-content", "Common patterns")
    assert "最小应用" not in dash_duo.find_element("#usage-content").text
    search_input = dash_duo.wait_for_element("#usage-search-query")
    assert search_input.get_attribute("placeholder") == "Type a component name to search..."
    assert dash_duo.driver.execute_script("return document.documentElement.lang") == "en-us"
    assert dash_duo.driver.title == "Dash Ant Design Documentation"

    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/button")
    dash_duo.wait_for_element("#usage-language-trigger .btn-inner")
    dash_duo.wait_for_contains_text("#usage-content", "Type presets")
    submenu_background = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.execute_script(
            """
            const submenu = document.querySelector(
                '#usage-sidebar-menu .ant-menu-submenu-open .ant-menu-sub'
            );
            return submenu ? getComputedStyle(submenu).backgroundColor : null;
            """
        )
    )
    assert submenu_background in {"rgb(0, 12, 23)", "rgba(0, 12, 23, 1)"}
    dash_duo.wait_for_contains_text("#usage-content", "Property Description Type Default Global config")
    dash_duo.wait_for_contains_text(
        "#usage-content",
        "Set the button color; defaults to primary when variant='solid'.",
    )
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 20
    button_debounce = dash_duo.find_element("#button-debounce-trigger")
    dash_duo.driver.execute_script(
        "arguments[0].click(); arguments[0].click(); arguments[0].click();",
        button_debounce,
    )
    dash_duo.wait_for_text_to_equal("#button-debounce-output", "n_clicks: 1")
    chinese_space_buttons = dash_duo.find_elements("#button-chinese-space > .ant-flex .ant-btn")
    assert [button.text.replace(" ", "") for button in chinese_space_buttons] == ["确定", "确定"]

    loading_button = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: next(
            (button for button in dash_duo.find_elements('[id*="button-loading-trigger"]') if button.text == "Icon Start"),
            False,
        )
    )
    loading_button.click()
    WebDriverWait(dash_duo.driver, 3).until(lambda _: "ant-btn-loading" in loading_button.get_attribute("class"))
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "ant-btn-loading" not in loading_button.get_attribute("class"))

    dash_duo.find_element("#button-multiple-primary").click()
    dash_duo.wait_for_text_to_equal("#button-multiple-output", "Clicked: primary")
    dash_duo.find_element("#button-multiple-actions").click()
    dash_duo.wait_for_text_to_equal("#button-multiple-output", "Clicked: Actions")
    dash_duo.find_element("#button-multiple-more").click()
    dash_duo.wait_for_element(".ant-dropdown-menu-item").click()
    dash_duo.wait_for_text_to_equal("#button-multiple-output", "Clicked: 1st item")

    dash_duo.find_element("#usage-language-trigger").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.find_element("#usage-language-trigger").get_attribute("aria-label") == "中文 / English"
    )
    assert [element.text for element in dash_duo.find_elements("#usage-language-trigger .btn-inner > span")] == [
        "中",
        "En",
    ]
    dash_duo.wait_for_contains_text("#usage-content", "语法糖")
    dash_duo.wait_for_contains_text("#usage-content", "属性 说明 类型 默认值 全局配置")
    dash_duo.wait_for_contains_text(
        "#usage-content",
        "设置按钮颜色；variant='solid' 时默认为 primary",
    )
    assert dash_duo.driver.execute_script("return document.documentElement.lang") == "zh-cn"
    assert_no_browser_errors(dash_duo)


def test_usage_skeleton_examples_render_and_toggle_loaded_content(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/skeleton")

    dash_duo.wait_for_contains_text("#usage-content", "骨架屏", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 7)
    assert dash_duo.find_elements("#skeleton-basic .ant-skeleton")
    assert dash_duo.find_elements("#skeleton-element .ant-skeleton-button")
    assert dash_duo.find_elements("#skeleton-element .ant-skeleton-avatar")
    assert dash_duo.find_elements("#skeleton-element .ant-skeleton-input")
    assert dash_duo.find_elements("#skeleton-element .ant-skeleton-image")

    dash_duo.find_element("#skeleton-children-toggle").click()
    dash_duo.wait_for_contains_text("#skeleton-children", "Ant Design，设计语言", timeout=10)
    assert not dash_duo.find_elements("#skeleton-children-content.ant-skeleton")
    assert_no_browser_errors(dash_duo)


def test_usage_overview_import_and_minimal_app_use_prism(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)

    def set_theme(theme):
        dash_duo.driver.execute_script(
            """
            localStorage.setItem(
                'usage-preferences',
                JSON.stringify({theme: arguments[0], locale: 'zh-cn', direction: 'ltr'})
            );
            """,
            theme,
        )
        dash_duo.driver.refresh()
        return WebDriverWait(dash_duo.driver, 30).until(
            lambda driver: (
                prisms
                if len(
                    prisms := driver.find_elements(
                        By.CSS_SELECTOR,
                        f"#usage-content .dac-prism.language-python[data-theme='{theme}']",
                    )
                )
                >= 3
                else False
            )
        )

    overview_prisms = set_theme("light")
    assert len(overview_prisms) >= 3
    assert overview_prisms[0].find_elements(By.CSS_SELECTOR, ".token.keyword")
    assert overview_prisms[0].get_attribute("data-copyable") == "true"
    assert overview_prisms[0].get_attribute("data-line-numbers") is None
    assert overview_prisms[1].find_elements(By.CSS_SELECTOR, ".token.keyword")
    assert overview_prisms[1].get_attribute("data-copyable") == "true"
    assert overview_prisms[1].get_attribute("data-line-numbers") == "true"
    light_background = overview_prisms[0].value_of_css_property("background-color")

    overview_prisms = set_theme("dark")
    dark_background = overview_prisms[0].value_of_css_property("background-color")
    assert light_background != dark_background
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_overview_component_mapping_table_filters(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)

    table = dash_duo.wait_for_element("#overview-naming-table", timeout=30)
    dash_duo.wait_for_contains_text("#overview-naming-table", "Button", timeout=30)
    assert "React 组件名称" in table.text
    assert "Dash 组件名称" in table.text
    dash_duo.wait_for_contains_text("#overview-naming-pagination-summary", "第 1–20 项", timeout=30)
    dash_duo.find_element("#overview-naming-page-size").click()
    page_size_option = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: next(
            (option for option in dash_duo.find_elements(".ant-select-item-option") if option.text == "50 条/页"),
            False,
        )
    )
    page_size_option.click()
    dash_duo.wait_for_contains_text("#overview-naming-pagination-summary", "第 1–50 项", timeout=30)

    dash_duo.wait_for_element(".ant-pagination-next", timeout=30).click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: (
            dash_duo.find_element(".ant-pagination-item-active").text == "2"
            and "第 51–100 项" in dash_duo.find_element("#overview-naming-pagination-summary").text
        )
    )

    dash_duo.find_element("#overview-naming-group").click()
    data_display_option = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: next(
            (option for option in dash_duo.find_elements(".ant-select-item-option") if option.text == "数据展示"),
            False,
        )
    )
    data_display_option.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: (
            "Table" in dash_duo.find_element("#overview-naming-table").text
            and "dac." not in dash_duo.find_element("#overview-naming-table").text
            and dash_duo.find_element(".ant-pagination-item-active").text == "1"
            and "第 1–40 项，共 40 个组件" in dash_duo.find_element("#overview-naming-pagination-summary").text
        )
    )

    dash_duo.find_element("#overview-naming-group").click()
    data_entry_option = WebDriverWait(dash_duo.driver, 30).until(
        lambda _: next(
            (option for option in dash_duo.find_elements(".ant-select-item-option") if option.text == "数据录入"),
            False,
        )
    )
    data_entry_option.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: (
            "Input" in dash_duo.find_element("#overview-naming-table").text
            and "dac." not in dash_duo.find_element("#overview-naming-table").text
            and dash_duo.find_element(".ant-pagination-item-active").text == "1"
            and "第 1–34 项，共 34 个组件" in dash_duo.find_element("#overview-naming-pagination-summary").text
        )
    )

    query = dash_duo.find_element("#overview-naming-query")
    query.send_keys("Input.Search")
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: (
            "SearchInput" in dash_duo.find_element("#overview-naming-table").text
            and "PasswordInput" not in dash_duo.find_element("#overview-naming-table").text
            and "dac." not in dash_duo.find_element("#overview-naming-table").text
            and dash_duo.find_element("#overview-naming-pagination-summary").text == "第 1–1 项，共 1 个组件"
        )
    )
    assert_no_browser_errors(dash_duo)


def test_usage_overview_prism_uses_dark_system_preference_on_first_render(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia",
        {"features": [{"name": "prefers-color-scheme", "value": "dark"}]},
    )
    dash_duo.driver.execute_script(
        """
        localStorage.setItem(
            'usage-preferences',
            JSON.stringify({theme: 'system', locale: 'zh-cn', direction: 'ltr'})
        );
        """
    )
    dash_duo.driver.refresh()

    prisms = WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            matches
            if len(
                matches := driver.find_elements(
                    By.CSS_SELECTOR,
                    "#usage-content .dac-prism[data-theme-preference='system'][data-theme='dark']",
                )
            )
            >= 5
            else False
        )
    )
    assert all(prism.value_of_css_property("background-color") == "rgba(31, 31, 31, 1)" for prism in prisms)
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_theme_dropdown_uses_official_trigger_and_marks_current_theme(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.execute_cdp_cmd(
        "Emulation.setEmulatedMedia",
        {"features": [{"name": "prefers-color-scheme", "value": "dark"}]},
    )
    dash_duo.driver.execute_script(
        """
        localStorage.setItem(
            'usage-preferences',
            JSON.stringify({theme: 'light', locale: 'zh-cn', direction: 'ltr'})
        );
        """
    )
    dash_duo.driver.refresh()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "light" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    assert "dark" not in dash_duo.driver.execute_script("return document.documentElement.className")
    body_font, input_font = dash_duo.driver.execute_script(
        """
        return [
            getComputedStyle(document.body).fontFamily,
            getComputedStyle(document.getElementById('usage-search-query')).fontFamily
        ];
        """
    )
    assert body_font.startswith("AlibabaSans")
    assert input_font.startswith("AlibabaSans")

    dash_duo.wait_for_element("#usage-theme-trigger", timeout=30)
    dash_duo.wait_for_element("#usage-theme-trigger .ant-btn-icon > span", timeout=30)

    def visible_theme_items():
        def find_theme_items(_):
            for menu in dash_duo.find_elements(".ant-dropdown-menu"):
                if not menu.is_displayed():
                    continue
                items = menu.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item")
                keys = [item.get_attribute("data-menu-id") or "" for item in items]
                joined_keys = " ".join(keys)
                if len(items) == 5 and all(
                    f"theme-{theme}" in joined_keys for theme in ("system", "light", "dark", "compact", "happy")
                ):
                    return items
            return False

        current_trigger = dash_duo.find_element("#usage-theme-trigger")
        ActionChains(dash_duo.driver).move_to_element(current_trigger).perform()
        return WebDriverWait(dash_duo.driver, 30).until(find_theme_items)

    items = visible_theme_items()
    assert [item.text for item in items] == [
        "跟随系统",
        "浅色主题",
        "暗黑主题",
        "紧凑主题",
        "快乐工作特效",
    ]
    assert items[0].find_elements(By.CSS_SELECTOR, ".anticon-sync")
    assert items[1].find_elements(By.CSS_SELECTOR, ".anticon-sun")
    assert items[2].find_elements(By.CSS_SELECTOR, ".anticon-moon")
    assert items[3].find_elements(By.CSS_SELECTOR, ".anticon-compress")
    assert items[4].find_elements(By.CSS_SELECTOR, ".anticon-smile")
    assert len([divider for divider in dash_duo.find_elements(".ant-dropdown-menu-item-divider") if divider.is_displayed()]) == 2
    assert not items[0].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[1].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert not items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert not items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    badge_size, menu_scroll_size, badge_follows_text = dash_duo.driver.execute_script(
        """
        const menu = [...document.querySelectorAll('.ant-dropdown-menu')]
            .find(element => element.offsetParent !== null);
        const badge = menu.querySelector('.ant-badge-status-dot');
        const label = badge.closest('.ant-dropdown-menu-item')
            .querySelector('.usage-theme-menu-label-text');
        const badgeStyle = getComputedStyle(badge);
        return [
            [parseFloat(badgeStyle.width), parseFloat(badgeStyle.height)],
            [menu.scrollWidth, menu.clientWidth],
            badge.getBoundingClientRect().left >= label.getBoundingClientRect().right,
        ];
        """
    )
    assert badge_size == [6, 6]
    assert menu_scroll_size[0] <= menu_scroll_size[1]
    assert badge_follows_text

    regular_height = dash_duo.find_element("#usage-search-query").size["height"]
    items[3].click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "compact" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.find_element("#usage-search-query").size["height"] < regular_height
    )
    items = visible_theme_items()
    assert items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")

    items[4].click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "happy-work" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.execute_script("return window.__usagePreferences?.happy") is True
    )
    items = visible_theme_items()
    assert items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")

    items[2].click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "dark" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    items = visible_theme_items()
    assert items[2].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert dash_duo.find_element("#usage-search-query").value_of_css_property("font-family").startswith("AlibabaSans")

    items[0].click()
    items = visible_theme_items()
    assert items[0].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    dash_duo.driver.refresh()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "compact" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    items = visible_theme_items()
    assert items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    assert items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    items[3].click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "compact" not in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    items = visible_theme_items()
    assert not items[3].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    items[4].click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "happy-work" not in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    items = visible_theme_items()
    assert not items[4].find_elements(By.CSS_SELECTOR, ".ant-badge-status-processing")
    dash_duo.driver.execute_cdp_cmd("Emulation.setEmulatedMedia", {"features": []})
    assert_no_browser_errors(dash_duo)


def test_usage_header_search_keyboard_navigation(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)

    search_input = dash_duo.wait_for_element("#usage-search-query", timeout=30)
    search_button = dash_duo.wait_for_element("#usage-search-button-mobile", timeout=30)
    input_search_icon = dash_duo.wait_for_element("#usage-search-input-icon", timeout=30)
    results_panel = dash_duo.wait_for_element("#usage-search-results-panel", timeout=30)
    assert search_input.tag_name == "input"
    assert search_input.is_displayed()
    assert input_search_icon.is_displayed()
    assert not search_button.is_displayed()
    assert search_input.get_attribute("placeholder") == "输入组件名称搜索..."
    assert results_panel.get_attribute("hidden") is not None
    assert not dash_duo.find_elements("#usage-search-modal")

    def focus_search():
        ActionChains(dash_duo.driver).key_down(Keys.CONTROL).send_keys("k").key_up(Keys.CONTROL).perform()
        WebDriverWait(dash_duo.driver, 30).until(lambda _: dash_duo.driver.switch_to.active_element == search_input)

    focus_search()
    assert float(search_input.value_of_css_property("height").removesuffix("px")) <= 48
    header_metrics = dash_duo.driver.execute_script(
        """
        const header = document.getElementById('usage-header');
        const content = header.nextElementSibling;
        const trigger = document.getElementById('usage-search-container');
        const headerRect = header.getBoundingClientRect();
        const contentRect = content.getBoundingClientRect();
        const rect = trigger.getBoundingClientRect();
        return {
            centerOffset: Math.abs(
                (rect.left + rect.width / 2) - (headerRect.left + headerRect.width / 2)
            ),
            backdropFilter: getComputedStyle(header).backdropFilter,
            translucentBackground: getComputedStyle(header).backgroundColor.includes('0.7'),
            contentTop: contentRect.top,
            contentHeight: contentRect.height,
            headerBottom: headerRect.bottom,
            headerHeight: headerRect.height,
            headerPosition: getComputedStyle(header).position,
            contentOverflowY: getComputedStyle(content).overflowY,
            contentPaddingTop: getComputedStyle(content).paddingTop,
            contentScrolls: content.scrollHeight > content.clientHeight,
            viewportHeight: window.innerHeight,
        };
        """
    )
    assert header_metrics["centerOffset"] < 2
    assert "blur" in header_metrics["backdropFilter"]
    assert "saturate" in header_metrics["backdropFilter"]
    assert header_metrics["translucentBackground"]
    assert header_metrics["headerPosition"] == "relative"
    assert abs(header_metrics["contentTop"] - header_metrics["headerBottom"]) <= 1
    assert header_metrics["contentOverflowY"] == "auto"
    assert header_metrics["contentScrolls"]
    assert abs(header_metrics["headerHeight"] + header_metrics["contentHeight"] - header_metrics["viewportHeight"]) <= 1
    assert float(header_metrics["contentPaddingTop"].removesuffix("px")) >= 20

    search_input.send_keys("button")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: results_panel.is_displayed())
    dash_duo.wait_for_element(
        '#usage-search-results .ant-menu-item-selected [data-search-key="button"]',
        timeout=30,
    )
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.execute_script(
            """
            return Array.from(
                document.querySelectorAll('#usage-search-results .ant-menu-item-group-title')
            ).map((element) => element.textContent).join('|') === '通用|数据录入|反馈';
            """
        )
    )
    search_input.send_keys(Keys.ARROW_DOWN)
    dash_duo.wait_for_element(
        '#usage-search-results .ant-menu-item-selected [data-search-key="float-button"]',
        timeout=30,
    )
    search_input.send_keys(Keys.ENTER)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.current_url.rstrip("/").endswith("/components/float-button")
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda _: not results_panel.is_displayed())

    focus_search()
    search_input.send_keys("button")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: results_panel.is_displayed())
    search_input.send_keys(Keys.ESCAPE)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: not results_panel.is_displayed())
    assert dash_duo.driver.switch_to.active_element != search_input

    focus_search()
    search_input.send_keys(Keys.CONTROL, "a")
    search_input.send_keys(Keys.BACKSPACE)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: not results_panel.is_displayed())

    search_input.send_keys("no-such-component")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: results_panel.is_displayed())
    dash_duo.wait_for_contains_text("#usage-search-results", "没有找到匹配结果")
    ActionChains(dash_duo.driver).click(dash_duo.find_element("#usage-content")).perform()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: not results_panel.is_displayed())
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_code_modal_stays_below_header_and_scrolls_long_code(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#usage-header", timeout=30)

    long_code = "\n".join(f"print({index})" for index in range(300))
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props('usage-demo-code-prism', {code: arguments[0]});
        window.dash_clientside.set_props('usage-demo-code-modal', {open: true});
        """,
        long_code,
    )
    dash_duo.wait_for_element(".usage-demo-code-modal .ant-modal-body", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.execute_script(
            """
            const body = document.querySelector('.usage-demo-code-modal .ant-modal-body');
            return body.scrollHeight > body.clientHeight;
            """
        )
    )

    metrics = dash_duo.driver.execute_script(
        """
        const header = document.getElementById('usage-header').getBoundingClientRect();
        const mask = document.querySelector('.usage-demo-code-modal .ant-modal-mask').getBoundingClientRect();
        const wrapper = document.querySelector('.usage-demo-code-modal .ant-modal-wrap').getBoundingClientRect();
        const modal = document.querySelector('.usage-demo-code-modal .ant-modal').getBoundingClientRect();
        const body = document.querySelector('.usage-demo-code-modal .ant-modal-body');
        return {
            headerBottom: header.bottom,
            maskTop: mask.top,
            wrapperTop: wrapper.top,
            wrapperBottom: wrapper.bottom,
            modalTop: modal.top,
            modalBottom: modal.bottom,
            bodyOverflowY: getComputedStyle(body).overflowY,
            viewportHeight: window.innerHeight,
        };
        """
    )
    assert abs(metrics["maskTop"] - metrics["headerBottom"]) <= 1
    assert abs(metrics["wrapperTop"] - metrics["headerBottom"]) <= 1
    assert abs(metrics["wrapperBottom"] - metrics["viewportHeight"]) <= 1
    assert metrics["modalTop"] >= metrics["headerBottom"]
    assert metrics["modalBottom"] <= metrics["viewportHeight"]
    assert metrics["bodyOverflowY"] == "auto"
    assert_no_browser_errors(dash_duo)


def test_usage_header_search_opens_from_mobile_button(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.set_window_size(600, 800)
    dash_duo.driver.refresh()

    search_button = dash_duo.wait_for_element("#usage-search-button-mobile", timeout=30)
    search_button_icon = dash_duo.wait_for_element("#usage-search-button-mobile .anticon", timeout=30)
    language_button = dash_duo.wait_for_element("#usage-language-trigger", timeout=30)
    search_input = dash_duo.wait_for_element("#usage-search-query", timeout=30)
    input_search_icon = dash_duo.wait_for_element("#usage-search-input-icon", timeout=30)
    results_panel = dash_duo.wait_for_element("#usage-search-results-panel", timeout=30)

    assert search_button.is_displayed()
    assert search_button_icon.rect["width"] == 16
    assert search_button_icon.rect["height"] == 16
    assert search_button.rect["x"] < language_button.rect["x"]
    assert not search_input.is_displayed()
    assert not input_search_icon.is_displayed()
    assert search_button.get_attribute("aria-expanded") == "false"
    mobile_header = dash_duo.driver.execute_script(
        """
        const searchElement = document.getElementById('usage-search-button-mobile');
        const languageElement = document.getElementById('usage-language-trigger');
        const search = searchElement.getBoundingClientRect();
        const language = languageElement.getBoundingClientRect();
        const breadcrumb = document.getElementById('page-header');
        return {
            buttonCenterOffset: Math.abs(
                (search.top + search.height / 2) - (language.top + language.height / 2)
            ),
            visibleBreadcrumbItems: Array.from(breadcrumb.querySelectorAll('ol > li'))
                .filter((item) => getComputedStyle(item).display !== 'none').length,
            breadcrumbHeight: breadcrumb.getBoundingClientRect().height,
        };
        """
    )
    assert mobile_header["buttonCenterOffset"] <= 1, mobile_header
    assert mobile_header["visibleBreadcrumbItems"] <= 2
    assert mobile_header["breadcrumbHeight"] <= 32

    search_button.click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: search_input.is_displayed())
    WebDriverWait(dash_duo.driver, 30).until(lambda _: dash_duo.driver.switch_to.active_element == search_input)
    assert search_button.get_attribute("aria-expanded") == "true"

    bounds = dash_duo.driver.execute_script(
        """
        const header = document.getElementById('usage-header').getBoundingClientRect();
        const search = document.getElementById('usage-search-container').getBoundingClientRect();
        const button = document.getElementById('usage-search-button-mobile').getBoundingClientRect();
        const breadcrumb = document.getElementById('page-header');
        return {
            headerLeft: header.left,
            headerRight: header.right,
            searchLeft: search.left,
            searchRight: search.right,
            searchTop: search.top,
            buttonLeft: button.left,
            breadcrumbDisplay: getComputedStyle(breadcrumb).display,
        };
        """
    )
    assert bounds["searchLeft"] >= bounds["headerLeft"]
    assert bounds["searchRight"] <= bounds["headerRight"]
    assert bounds["searchRight"] <= bounds["buttonLeft"]
    assert bounds["breadcrumbDisplay"] == "none"

    search_input.send_keys("button")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: results_panel.is_displayed())
    search_button.click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: not search_input.is_displayed())
    assert search_button.get_attribute("aria-expanded") == "false"
    assert dash_duo.find_element("#page-header").is_displayed()
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_not_found_page_returns_to_home(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    base_url = dash_duo.server_url.rstrip("/")
    dash_duo.driver.get(f"{base_url}/missing-page")

    dash_duo.wait_for_contains_text(".ant-result-subtitle", "你访问的页面貌似不存在？", timeout=30)
    home_button = dash_duo.wait_for_element(".ant-result-extra .ant-btn-primary", timeout=30)
    assert home_button.text == "返回Dash Ant Design首页"
    assert home_button.get_attribute("href") == f"{base_url}/"

    home_button.click()
    WebDriverWait(dash_duo.driver, 30).until(lambda _: dash_duo.driver.current_url == f"{base_url}/")
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_direction_toggle_updates_config_provider_and_persists(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.execute_script("localStorage.removeItem('usage-preferences')")
    dash_duo.driver.refresh()

    trigger = dash_duo.wait_for_element("#usage-direction-trigger", timeout=30)
    dash_duo.wait_for_element("#usage-direction-trigger .ant-btn-icon > span", timeout=30)
    assert dash_duo.driver.execute_script("return document.documentElement.dir") == "ltr"
    assert trigger.get_attribute("aria-label") == "LTR"

    button_metrics = dash_duo.driver.execute_script(
        """
        return ['usage-language-trigger', 'usage-direction-trigger', 'usage-theme-trigger'].map(id => {
            const style = getComputedStyle(document.getElementById(id));
            return [style.width, style.height, style.paddingTop, style.paddingRight,
                    style.paddingBottom, style.paddingLeft];
        });
        """
    )
    assert button_metrics == [["32px", "32px", "0px", "0px", "0px", "0px"]] * 3
    icon_metrics = dash_duo.driver.execute_script(
        """
        return ['usage-language-trigger', 'usage-direction-trigger', 'usage-theme-trigger'].map(id => {
            const icon = document.querySelector(`#${id} .ant-btn-icon > *`);
            const style = getComputedStyle(icon);
            return [style.width, style.height];
        });
        """
    )
    assert icon_metrics == [
        ["20px", "20px"],
        ["16px", "16px"],
        ["16px", "16px"],
    ]

    trigger.click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.execute_script("return document.documentElement.dir") == "rtl"
    )
    WebDriverWait(dash_duo.driver, 30).until(lambda _: bool(dash_duo.find_elements(".ant-layout-rtl")))
    assert trigger.get_attribute("aria-label") == "RTL"
    assert dash_duo.driver.execute_script(
        """
        const icon = document.querySelector('#usage-direction-trigger .ant-btn-icon > span');
        return getComputedStyle(icon).transform.startsWith('matrix(-1');
        """
    )
    dash_duo.driver.execute_script("dash_clientside.set_props('usage-demo-code-modal', {open: true})")
    prism = dash_duo.wait_for_element(".dac-prism", timeout=30)
    assert prism.get_attribute("dir") == "ltr"
    assert prism.value_of_css_property("direction") == "ltr"

    dash_duo.driver.refresh()
    trigger = dash_duo.wait_for_element("#usage-direction-trigger", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.driver.execute_script("return document.documentElement.dir") == "rtl"
    )
    assert trigger.get_attribute("aria-label") == "RTL"
    assert_no_browser_errors(
        dash_duo,
        ignored_network_hosts=("unpkg.com", "cdn.jsdelivr.net/gh/plotly/dash"),
    )


def test_usage_top_progress_only_tracks_route_loading(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/button")
    dash_duo.wait_for_element("#feedback-auto-spin-demo", timeout=30)
    dash_duo.driver.execute_script(
        """
        window.__usageProgressMounts = 0;
        window.__usageProgressObserver = new MutationObserver(function (mutations) {
            mutations.forEach(function (mutation) {
                mutation.addedNodes.forEach(function (node) {
                    if (node.nodeType !== Node.ELEMENT_NODE) return;
                    if (node.id === 'nprogress' || node.querySelector?.('#nprogress')) {
                        window.__usageProgressMounts += 1;
                    }
                });
            });
        });
        window.__usageProgressObserver.observe(document.body, {childList: true, subtree: true});
        """
    )

    button = dash_duo.find_element("#feedback-auto-spin-demo")
    button.click()
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "ant-btn-loading" in button.get_attribute("class"))
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "ant-btn-loading" not in button.get_attribute("class"))
    assert dash_duo.driver.execute_script("return window.__usageProgressMounts") == 0

    dash_duo.find_element('#usage-sidebar-menu a[href$="/components/float-button"]').click()
    dash_duo.wait_for_contains_text("#usage-content", "悬浮按钮", timeout=10)
    WebDriverWait(dash_duo.driver, 5).until(lambda _: dash_duo.driver.execute_script("return window.__usageProgressMounts") > 0)
    dash_duo.driver.execute_script("window.__usageProgressObserver.disconnect()")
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


def test_usage_float_button_examples_render_and_report_dash_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/float-button")

    dash_duo.wait_for_contains_text("#usage-content", "基本")
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 12)
    float_button_debounce = dash_duo.find_element("#float-button-debounce-trigger")
    dash_duo.driver.execute_script(
        "arguments[0].click(); arguments[0].click(); arguments[0].click();",
        float_button_debounce,
    )
    dash_duo.wait_for_text_to_equal("#float-button-debounce-output", "n_clicks: 1")
    assert [title.text for title in dash_duo.find_elements("#usage-content h4")[-3:]] == [
        "FloatButton",
        "FloatButtonGroup",
        "BackTop",
    ]

    dash_duo.find_element("#float-button-basic-trigger").click()
    dash_duo.wait_for_text_to_equal("#float-button-basic-output", "n_clicks: 1")

    dash_duo.find_element("#float-button-menu-click").click()
    dash_duo.wait_for_text_to_equal("#float-button-menu-output", "click open: True")

    hover_group = dash_duo.find_element("#float-button-menu-hover")
    ActionChains(dash_duo.driver).move_to_element(hover_group).perform()
    dash_duo.wait_for_text_to_equal("#float-button-menu-hover-output", "hover open: True")

    controlled_switch = dash_duo.find_element("#float-button-controlled-switch")
    controlled_switch.click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "ant-switch-checked" not in controlled_switch.get_attribute("class"))

    scroll_area = dash_duo.find_element("#float-button-back-top-scroll")
    dash_duo.driver.execute_script(
        "arguments[0].scrollTop = arguments[0].scrollHeight;",
        scroll_area,
    )
    back_top = WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            dash_duo.find_element("#float-button-back-top-trigger")
            if dash_duo.find_element("#float-button-back-top-trigger").is_displayed()
            else False
        )
    )
    dash_duo.driver.execute_script("arguments[0].click();", back_top)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: dash_duo.driver.execute_script("return document.getElementById('float-button-back-top-scroll').scrollTop") == 0
    )
    dash_duo.wait_for_text_to_equal("#float-button-back-top-output", "n_clicks: 1")
    assert_no_browser_errors(dash_duo)


def test_usage_flex_examples_render_and_update_layout_props(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/flex")

    dash_duo.wait_for_contains_text("#usage-content", "基本布局", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 5

    direction_options = dash_duo.find_elements("#flex-basic-orientation .ant-radio-wrapper")
    direction_options[1].click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _: "ant-flex-vertical" in dash_duo.find_element("#flex-basic-preview").get_attribute("class")
    )

    justify_options = dash_duo.find_elements("#flex-align-justify .ant-segmented-item")
    justify_options[3].click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _: "ant-flex-justify-space-between" in dash_duo.find_element("#flex-align-preview").get_attribute("class")
    )

    gap_options = dash_duo.find_elements("#flex-gap-size .ant-radio-wrapper")
    dash_duo.driver.execute_script("arguments[0].click();", gap_options[-1])
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _: dash_duo.find_element("#flex-gap-slider").value_of_css_property("display") != "none"
    )
    dash_duo.driver.execute_script('window.dash_clientside.set_props("flex-gap-slider", { value: 24 });')
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _: dash_duo.find_element("#flex-gap-preview").value_of_css_property("gap") == "24px"
    )

    assert_no_browser_errors(dash_duo, ignored_network_hosts=("alipayobjects.com",))


def test_usage_grid_examples_render_and_update_responsive_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/grid")

    dash_duo.wait_for_contains_text("#usage-content", "基础栅格", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 13
    assert len(dash_duo.find_elements("#grid-playground-row > .ant-col")) == 8
    assert len(dash_duo.find_elements("#grid-playground-another-row > .ant-col")) == 4

    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("grid-playground-horizontal", { value: 3 });
        window.dash_clientside.set_props("grid-playground-vertical", { value: 2 });
        window.dash_clientside.set_props("grid-playground-count", { value: 1 });
        """
    )
    dash_duo.wait_for_text_to_equal("#grid-playground-horizontal-value", "32")
    dash_duo.wait_for_text_to_equal("#grid-playground-vertical-value", "24")
    WebDriverWait(dash_duo.driver, 5).until(lambda _: len(dash_duo.find_elements("#grid-playground-row > .ant-col")) == 6)
    WebDriverWait(dash_duo.driver, 5).until(lambda _: len(dash_duo.find_elements("#grid-playground-another-row > .ant-col")) == 3)
    assert "gutter=[32, 24]" in dash_duo.find_element("#grid-playground-code").text
    assert dash_duo.find_element("#grid-playground-code").text.count("dac.Col(span=8)") == 6
    assert dash_duo.find_element("#grid-playground-another-code").text.count("dac.Col(span=8)") == 3
    WebDriverWait(dash_duo.driver, 5).until(lambda _: len(dash_duo.find_elements("#grid-breakpoint-output .ant-tag")) == 7)
    assert any("ant-tag-blue" in tag.get_attribute("class") for tag in dash_duo.find_elements("#grid-breakpoint-output .ant-tag"))
    dash_duo.driver.execute_script(
        """
        window.dash_clientside.set_props("usage-preferences", {
            data: { theme: "light", locale: "en-us", direction: "ltr" }
        });
        """
    )
    dash_duo.wait_for_contains_text("#usage-content", "Align Top")
    dash_duo.wait_for_contains_text("#usage-content", "Responsive")
    dash_duo.wait_for_contains_text("#usage-content", "Horizontal Gutter (px):")
    dash_duo.wait_for_contains_text("#grid-playground-row", "Column")
    assert_no_browser_errors(dash_duo)


def test_usage_anchor_examples_render_and_report_dash_state(dash_duo):
    def target_is_visible(target_id):
        return dash_duo.driver.execute_script(
            """
            const content = document.getElementById('usage-content-scroll').getBoundingClientRect();
            const target = document.getElementById(arguments[0]).getBoundingClientRect();
            return target.top >= content.top && target.top < content.bottom;
            """,
            target_id,
        )

    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/anchor")

    dash_duo.wait_for_contains_text("#usage-content", "最简单的锚点导航用法", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 9)
    assert len(dash_duo.find_elements('[data-usage-demo-id="anchor-static"] .ant-anchor-link')) == 5
    assert dash_duo.find_elements('[data-usage-demo-id="anchor-horizontal"] .ant-anchor-wrapper-horizontal')
    horizontal_viewport = dash_duo.find_element(".anchor-horizontal-viewport")
    horizontal_anchor = dash_duo.find_element(".anchor-horizontal-viewport .ant-anchor-wrapper-horizontal .ant-anchor")
    scrollbar_styles = dash_duo.driver.execute_script(
        """
        const viewport = arguments[0];
        const anchor = arguments[1];
        return [
            getComputedStyle(anchor).scrollbarWidth,
            getComputedStyle(anchor, '::-webkit-scrollbar').display,
            viewport.scrollHeight > viewport.clientHeight,
        ];
        """,
        horizontal_viewport,
        horizontal_anchor,
    )
    assert scrollbar_styles == ["none", "none", True]
    assert_no_browser_errors(dash_duo)

    api_link = dash_duo.find_element('[data-usage-demo-id="anchor-static"] a[href="#api"]')
    dash_duo.driver.execute_script("arguments[0].click();", api_link)
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.driver.execute_script("return window.location.hash") == "#api")
    WebDriverWait(dash_duo.driver, 10).until(lambda _: target_is_visible("api"))

    static_link = dash_duo.find_element('[data-usage-demo-id="anchor-static"] a[href="#anchor-static"]')
    dash_duo.driver.execute_script("arguments[0].click();", static_link)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: dash_duo.driver.execute_script("return window.location.hash") == "#anchor-static"
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: target_is_visible("anchor-static"))

    highlighted = dash_duo.find_element('[data-usage-demo-id="anchor-custom-highlight"] a[href="#anchor-static"]')
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "ant-anchor-link-title-active" in highlighted.get_attribute("class"))

    highlight_api_link = dash_duo.find_element('[data-usage-demo-id="anchor-custom-highlight"] a[href="#api"]')
    dash_duo.driver.execute_script("arguments[0].click();", highlight_api_link)
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.driver.execute_script("return window.location.hash") == "#api")
    WebDriverWait(dash_duo.driver, 10).until(lambda _: target_is_visible("api"))
    assert "ant-anchor-link-title-active" in highlighted.get_attribute("class")

    click_link = dash_duo.find_element('[data-usage-demo-id="anchor-on-click"] a[href="#anchor-basic"]')
    dash_duo.driver.execute_script("arguments[0].click();", click_link)
    dash_duo.wait_for_text_to_equal(
        "#anchor-click-output",
        "clickedLink=#anchor-basic, n_clicks=1",
        timeout=10,
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: target_is_visible("anchor-basic"))
    assert dash_duo.driver.execute_script("return window.location.hash") == "#anchor-basic"

    change_link = dash_duo.find_element('[data-usage-demo-id="anchor-on-change"] a[href="#api"]')
    dash_duo.driver.execute_script("arguments[0].click();", change_link)
    dash_duo.wait_for_contains_text("#anchor-change-output", "activeLink=#api", timeout=10)
    dash_duo.wait_for_contains_text("#anchor-change-output", "n_changes=", timeout=10)
    WebDriverWait(dash_duo.driver, 10).until(lambda _: target_is_visible("api"))
    assert dash_duo.driver.execute_script("return window.location.hash") == "#api"
    assert_no_browser_errors(dash_duo)


def test_usage_breadcrumb_examples_render_and_report_dash_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/breadcrumb")

    dash_duo.wait_for_contains_text("#usage-content", "最简单的面包屑用法", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 8
    assert len(dash_duo.find_elements('[data-usage-demo-id="breadcrumb-basic"] .ant-breadcrumb-link')) == 4
    assert dash_duo.find_elements('[data-usage-demo-id="breadcrumb-icon"] .anticon-home')
    parameter_links = dash_duo.find_elements('[data-usage-demo-id="breadcrumb-params"] .ant-breadcrumb-link a')
    assert [link.get_attribute("href") for link in parameter_links] == [
        f"{dash_duo.server_url.rstrip('/')}/users",
        f"{dash_duo.server_url.rstrip('/')}/users/1",
    ]
    assert parameter_links[1].text == "1"
    assert dash_duo.find_elements('[data-usage-demo-id="breadcrumb-separator-item"] .ant-breadcrumb-separator')

    object_style = dash_duo.find_element('[aria-label="Breadcrumb with Object"]')
    function_style = dash_duo.find_element('[aria-label="Breadcrumb with Function"]')
    assert object_style.value_of_css_property("border-top-color") == "rgba(240, 240, 240, 1)"
    assert object_style.find_element(By.CSS_SELECTOR, ".ant-breadcrumb-link").value_of_css_property("color") == (
        "rgba(24, 144, 255, 1)"
    )
    assert function_style.value_of_css_property("border-top-color") == "rgba(245, 239, 255, 1)"
    assert function_style.find_element(By.CSS_SELECTOR, ".ant-breadcrumb-link").value_of_css_property("color") == (
        "rgba(143, 135, 241, 1)"
    )

    click_items = dash_duo.find_elements('[data-usage-demo-id="breadcrumb-click-state"] .ant-breadcrumb-link')
    click_items[1].click()
    dash_duo.wait_for_text_to_equal("#breadcrumb-click-output", "activeKey=components, n_clicks=1")

    dropdown_item = dash_duo.find_elements('[data-usage-demo-id="breadcrumb-dropdown"] .ant-breadcrumb-link')[2]
    ActionChains(dash_duo.driver).move_to_element(dropdown_item).perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: any(element.is_displayed() for element in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu"))
    )
    assert_no_browser_errors(dash_duo)


def test_usage_dropdown_examples_render_without_browser_errors(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/dropdown")

    dash_duo.wait_for_contains_text("#usage-content", "最简单的下拉菜单", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 16
    assert len(dash_duo.find_elements('[data-usage-demo-id="dropdown-placement"] > .ant-space .ant-dropdown-trigger')) == 12
    assert len(dash_duo.find_elements('[data-usage-demo-id="dropdown-arrow-center"] > .ant-space .ant-dropdown-trigger')) == 6
    assert dash_duo.find_elements('[data-usage-demo-id="dropdown-button"] .ant-space-compact')
    context_target = dash_duo.find_element("#dropdown-context-target")
    context_widths = dash_duo.driver.execute_script(
        """
        const target = arguments[0];
        const trigger = target.closest('[data-dac-ref-target]');
        return [target.getBoundingClientRect().width, trigger.getBoundingClientRect().width];
        """,
        context_target,
    )
    assert abs(context_widths[0] - context_widths[1]) < 1
    assert context_widths[0] >= 320
    dash_duo.driver.execute_script("document.documentElement.classList.remove('dark')")
    assert context_target.value_of_css_property("background-color") == "rgba(245, 245, 245, 1)"
    dash_duo.driver.execute_script("document.documentElement.classList.add('dark')")
    assert context_target.value_of_css_property("background-color") == "rgba(0, 0, 0, 1)"
    dash_duo.driver.execute_script("document.documentElement.classList.remove('dark')")

    dash_duo.wait_for_text_to_equal("#dropdown-selectable-output", "当前选择：2, 3")
    selectable_trigger = next(
        trigger
        for trigger in dash_duo.find_elements('[data-usage-demo-id="dropdown-selectable"] .ant-dropdown-trigger')
        if trigger.text == "多选菜单"
    )
    assert selectable_trigger.size["width"] < 240

    def visible_selectable_items(driver):
        items = [
            item
            for item in driver.find_elements(By.CSS_SELECTOR, ".ant-dropdown-menu-item")
            if item.is_displayed() and item.text in {"选项 1", "选项 2", "选项 3"}
        ]
        return items if len(items) == 3 else False

    selectable_trigger.click()
    selectable_items = WebDriverWait(dash_duo.driver, 5).until(visible_selectable_items)
    next(item for item in selectable_items if item.text == "选项 1").click()
    dash_duo.wait_for_text_to_equal("#dropdown-selectable-output", "当前选择：2, 3, 1")

    if not visible_selectable_items(dash_duo.driver):
        selectable_trigger.click()
    selectable_items = WebDriverWait(dash_duo.driver, 5).until(visible_selectable_items)
    next(item for item in selectable_items if item.text == "选项 2").click()
    dash_duo.wait_for_text_to_equal("#dropdown-selectable-output", "当前选择：3, 1")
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


def test_usage_menu_examples_render_and_report_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/menu")

    dash_duo.wait_for_contains_text("#usage-content", "顶部导航", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 12)

    styled_menu = dash_duo.find_elements('[data-usage-demo-id="menu-style-class"] .ant-menu')[1]
    assert styled_menu.value_of_css_property("background-color") == "rgba(240, 249, 255, 0.6)"

    mode_switch = dash_duo.wait_for_element("#menu-mode-switch", timeout=30)
    mode_switch.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: "ant-menu-vertical" in dash_duo.find_element("#menu-switch-demo").get_attribute("class")
    )
    external_link = dash_duo.find_element('#menu-switch-demo a[href="https://ant.design"]')
    link_item = external_link.find_element(By.XPATH, "./ancestor::li")
    link_rect = external_link.rect
    item_rect = link_item.rect
    assert external_link.text == "Ant Design"
    assert item_rect["y"] <= link_rect["y"] < item_rect["y"] + item_rect["height"]

    popup_trigger = dash_duo.find_element('[data-usage-demo-id="menu-custom-popup"] .ant-menu-submenu')
    ActionChains(dash_duo.driver).move_to_element(popup_trigger).perform()
    popup = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, "[data-menu-navigation-popup]")
                if element.is_displayed()
            ),
            False,
        )
    )
    grid = popup.find_element(By.CSS_SELECTOR, "[data-menu-navigation-grid]")
    assert popup.size["width"] >= 480
    assert grid.value_of_css_property("grid-template-columns").count("px") == 2
    assert popup.value_of_css_property("background-color") == "rgba(255, 255, 255, 1)"
    assert "Getting Started" not in popup.text
    assert "快速开始" in popup.text
    assert "模板" in popup.text

    state_items = dash_duo.find_elements("#menu-state-demo .ant-menu-item")
    state_items[1].click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "2" in dash_duo.find_element("#menu-state-output").text)

    dash_duo.driver.execute_script(
        """
        localStorage.setItem(
            'usage-preferences',
            JSON.stringify({
                theme: 'dark',
                compact: false,
                happy: false,
                locale: 'zh-cn',
                direction: 'ltr'
            })
        );
        """
    )
    dash_duo.driver.refresh()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: "dark" in dash_duo.driver.execute_script("return document.documentElement.className")
    )
    dark_popup_trigger = dash_duo.find_element('[data-usage-demo-id="menu-custom-popup"] .ant-menu-submenu')
    ActionChains(dash_duo.driver).move_to_element(dark_popup_trigger).perform()
    dark_popup = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, "[data-menu-navigation-popup]")
                if element.is_displayed()
            ),
            False,
        )
    )
    assert dark_popup.value_of_css_property("background-color") == "rgba(31, 31, 31, 1)"
    dark_popup_title = dark_popup.find_element(By.TAG_NAME, "h3")
    assert "dark:text-white/[0.88]" in dark_popup.get_attribute("class")
    assert dark_popup_title.value_of_css_property("color") != "rgba(0, 0, 0, 0)"
    assert_no_browser_errors(dash_duo)


def test_usage_pagination_examples_render_and_report_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/pagination")

    dash_duo.wait_for_contains_text("#usage-content", "基础分页器", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 13

    total_demo = dash_duo.find_element('[data-usage-demo-id="pagination-total"]')
    assert "总计 85 条数据" in total_demo.text
    assert "1-20 / 85 条数据" in total_demo.text

    item_render_demo = dash_duo.find_element('[data-usage-demo-id="pagination-item-render"]')
    assert "上一页" in item_render_demo.text
    assert "下一页" in item_render_demo.text

    semantic_demo = dash_duo.find_element('[data-usage-demo-id="pagination-style-class"]')
    semantic_roots = semantic_demo.find_elements(By.CSS_SELECTOR, ".ant-pagination")
    assert semantic_roots[0].value_of_css_property("border-top-style") == "dashed"
    styled_item = semantic_roots[1].find_element(By.CSS_SELECTOR, ".ant-pagination-item")
    assert styled_item.value_of_css_property("background-color") == "rgba(200, 200, 200, 0.3)"

    controlled_demo = dash_duo.find_element('[data-usage-demo-id="pagination-controlled"]')
    controlled_demo.find_element(By.CSS_SELECTOR, ".ant-pagination-item-4").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "ant-pagination-item-active"
            in controlled_demo.find_element(By.CSS_SELECTOR, ".ant-pagination-item-4").get_attribute("class")
        )
    )

    state_card = dash_duo.find_element('[data-usage-demo-id="pagination-dash-state"]')
    state_demo = state_card.find_element(By.CSS_SELECTOR, ".ant-pagination")
    state_demo.find_element(By.CSS_SELECTOR, ".ant-pagination-item-3").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "current=3" in dash_duo.find_element("#pagination-state-output").text
            and "n_changes=1" in dash_duo.find_element("#pagination-state-output").text
        )
    )

    state_demo.find_element(By.CSS_SELECTOR, ".ant-pagination-options-size-changer").click()
    size_option = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (
                option
                for option in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
                if option.is_displayed() and "20" in option.text
            ),
            False,
        )
    )
    size_option.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "pageSize=20" in dash_duo.find_element("#pagination-state-output").text
            and "n_page_size_changes=1" in dash_duo.find_element("#pagination-state-output").text
        )
    )

    assert_no_browser_errors(dash_duo)


def test_usage_steps_examples_render_and_report_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/steps")

    dash_duo.wait_for_contains_text("#usage-content", "基本用法", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 15)

    custom_dot_demo = dash_duo.find_element('[data-usage-demo-id="steps-custom-progress-dot"]')
    custom_dots = custom_dot_demo.find_elements(By.CSS_SELECTOR, ".ant-steps-item-icon")
    expected_statuses = ["finish", "process", "wait", "wait"]
    assert len(custom_dots) == len(expected_statuses)
    for index, (custom_dot, status) in enumerate(zip(custom_dots, expected_statuses, strict=True)):
        ActionChains(dash_duo.driver).move_to_element(custom_dot).perform()
        WebDriverWait(dash_duo.driver, 10).until(
            lambda _, index=index, status=status: (
                dash_duo.find_element(".ant-tooltip:not(.ant-tooltip-hidden) .ant-tooltip-container").text
                == f"step {index} status: {status}"
            )
        )

    semantic_demo = dash_duo.find_element('[data-usage-demo-id="steps-style-class"]')
    navigation_root = semantic_demo.find_element(By.CSS_SELECTOR, ".ant-steps-navigation")
    assert navigation_root.value_of_css_property("border-top-color") == "rgba(24, 144, 255, 1)"

    max_count_demo = dash_duo.find_element('[data-usage-demo-id="steps-max-count"]')
    max_count_prev = max_count_demo.find_element(By.CSS_SELECTOR, "#steps-max-count-prev")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", max_count_prev)
    max_count_prev.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: "步骤 3" in max_count_demo.find_element(By.CSS_SELECTOR, ".ant-steps-item-process").text
    )

    clickable_demo = dash_duo.find_element('[data-usage-demo-id="steps-clickable"]')
    clickable_step = clickable_demo.find_elements(
        By.CSS_SELECTOR,
        "#steps-clickable-horizontal .ant-steps-item",
    )[1]
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", clickable_step)
    clickable_step.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "步骤 2"
            in clickable_demo.find_element(
                By.CSS_SELECTOR,
                "#steps-clickable-vertical .ant-steps-item-process",
            ).text
        )
    )

    panel_demo = dash_duo.find_element('[data-usage-demo-id="steps-panel"]')
    panel_step = panel_demo.find_elements(By.CSS_SELECTOR, "#steps-panel-outlined .ant-steps-item")[2]
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", panel_step)
    panel_step.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "步骤 3"
            in panel_demo.find_element(
                By.CSS_SELECTOR,
                "#steps-panel-filled .ant-steps-item-process",
            ).text
        )
    )

    navigation_demo = dash_duo.find_element('[data-usage-demo-id="steps-navigation"]')
    navigation_step = navigation_demo.find_elements(
        By.CSS_SELECTOR,
        "#steps-navigation-default .ant-steps-item",
    )[2]
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", navigation_step)
    navigation_step.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: all(
            "步骤 3" in navigation_demo.find_element(By.CSS_SELECTOR, f"#{steps_id} .ant-steps-item-active").text
            or "当前处理" in navigation_demo.find_element(By.CSS_SELECTOR, f"#{steps_id} .ant-steps-item-active").text
            for steps_id in (
                "steps-navigation-small",
                "steps-navigation-default",
                "steps-navigation-disabled",
            )
        )
    )

    state_card = dash_duo.find_element('[data-usage-demo-id="steps-dash-state"]')
    state_steps = state_card.find_elements(By.CSS_SELECTOR, ".ant-steps-item")
    state_steps[1].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "current=1" in dash_duo.find_element("#steps-state-output").text
            and "n_changes=1" in dash_duo.find_element("#steps-state-output").text
        )
    )

    assert_no_browser_errors(dash_duo)


def test_usage_tabs_examples_render_and_report_state(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/tabs")

    dash_duo.wait_for_contains_text("#usage-content", "基本", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 16)

    indicator_demo = dash_duo.find_element('[data-usage-demo-id="tabs-indicator"]')
    indicator_segmented = indicator_demo.find_element(By.CSS_SELECTOR, ".ant-segmented")
    assert indicator_segmented.value_of_css_property("margin-bottom") == "8px"
    assert indicator_segmented.size["width"] < indicator_demo.size["width"]
    indicator_demo.find_elements(By.CSS_SELECTOR, ".ant-segmented-item")[0].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "ant-segmented-item-selected"
            in indicator_demo.find_elements(By.CSS_SELECTOR, ".ant-segmented-item")[0].get_attribute("class")
        )
    )
    indicator_tab = indicator_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-tab")
    indicator_bar = indicator_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-ink-bar")
    WebDriverWait(dash_duo.driver, 10).until(lambda _: abs(indicator_bar.rect["x"] - indicator_tab.rect["x"]) <= 1)

    semantic_demo = dash_duo.find_element('[data-usage-demo-id="tabs-style-class"]')
    semantic_roots = semantic_demo.find_elements(By.CSS_SELECTOR, ".ant-tabs")
    assert semantic_roots[0].value_of_css_property("border-top-style") == "dashed"
    assert semantic_roots[1].value_of_css_property("background-color") != "rgba(0, 0, 0, 0)"

    editable_demo = dash_duo.find_element('[data-usage-demo-id="tabs-editable"]')
    editable_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-nav-add").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(editable_demo.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab")) == 4)
    editable_demo.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab-remove")[-1].click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(editable_demo.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab")) == 3)

    custom_add_demo = dash_duo.find_element('[data-usage-demo-id="tabs-custom-add"]')
    custom_add_demo.find_element(By.CSS_SELECTOR, "#tabs-custom-add-button").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: len(custom_add_demo.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab")) == 3)

    sticky_demo = dash_duo.find_element('[data-usage-demo-id="tabs-custom-tab-bar"]')
    sticky_nav = sticky_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-nav")
    sticky_box = sticky_nav.find_element(By.XPATH, "..")
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: sticky_box.value_of_css_property("position") == "sticky" and sticky_box.value_of_css_property("top") == "64px"
    )

    draggable_demo = dash_duo.find_element('[data-usage-demo-id="tabs-draggable"]')
    draggable_tabs = draggable_demo.find_elements(By.CSS_SELECTOR, "[data-dnd-sortable]")
    assert [tab.text for tab in draggable_tabs] == ["标签页 1", "标签页 2", "标签页 3"]
    assert all("ant-tabs-tab" in tab.get_attribute("class").split() for tab in draggable_tabs)
    ActionChains(dash_duo.driver).move_to_element(draggable_tabs[1]).click_and_hold().pause(0.3).release().perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            draggable_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-tab-active").text == "标签页 2"
            and "标签页 2 的内容" in draggable_demo.text
        )
    )
    draggable_tabs[0].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: draggable_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-tab-active").text == "标签页 1"
    )
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", draggable_tabs[0])
    (
        ActionChains(dash_duo.driver)
        .move_to_element(draggable_tabs[0])
        .click_and_hold()
        .pause(0.2)
        .move_by_offset(20, 0)
        .pause(0.1)
        .move_by_offset(180, 0)
        .pause(0.4)
        .release()
        .perform()
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            [tab.text for tab in draggable_demo.find_elements(By.CSS_SELECTOR, "[data-dnd-sortable]")]
            == ["标签页 2", "标签页 3", "标签页 1"]
        )
    )
    draggable_tabs = draggable_demo.find_elements(By.CSS_SELECTOR, "[data-dnd-sortable]")
    draggable_bar = draggable_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-ink-bar")
    active_draggable_tab = next(tab for tab in draggable_tabs if "ant-tabs-tab-active" in tab.get_attribute("class").split())
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            abs(
                (active_draggable_tab.rect["x"] + active_draggable_tab.rect["width"] / 2)
                - (draggable_bar.rect["x"] + draggable_bar.rect["width"] / 2)
            )
            <= 1
        )
    )
    draggable_tabs[0].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            draggable_demo.find_element(By.CSS_SELECTOR, ".ant-tabs-tab-active").text == "标签页 2"
            and "标签页 2 的内容" in draggable_demo.text
        )
    )

    state_card = dash_duo.find_element('[data-usage-demo-id="tabs-dash-state"]')
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "activeKey=1" in dash_duo.find_element("#tabs-state-output").text
            and "clickedKey=None" in dash_duo.find_element("#tabs-state-output").text
            and "n_changes=0" in dash_duo.find_element("#tabs-state-output").text
            and "n_clicks=0" in dash_duo.find_element("#tabs-state-output").text
        )
    )
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", state_card)
    state_card.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab")[0].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "activeKey=1" in dash_duo.find_element("#tabs-state-output").text
            and "clickedKey=1" in dash_duo.find_element("#tabs-state-output").text
            and "n_changes=0" in dash_duo.find_element("#tabs-state-output").text
            and "n_clicks=1" in dash_duo.find_element("#tabs-state-output").text
        )
    )
    state_card.find_elements(By.CSS_SELECTOR, ".ant-tabs-tab")[1].click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: (
            "activeKey=2" in dash_duo.find_element("#tabs-state-output").text
            and "clickedKey=2" in dash_duo.find_element("#tabs-state-output").text
            and "n_changes=1" in dash_duo.find_element("#tabs-state-output").text
            and "n_clicks=2" in dash_duo.find_element("#tabs-state-output").text
        )
    )

    assert_no_browser_errors(dash_duo)


def test_usage_layout_examples_render_and_custom_trigger_collapses_sider(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/layout")

    dash_duo.wait_for_contains_text("#usage-content", "基本结构", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 10

    side_trigger = dash_duo.find_element('[data-usage-demo-id="layout-side"] .ant-layout-sider-trigger')
    assert side_trigger.value_of_css_property("position") == "absolute"
    side_sider = dash_duo.find_element("#layout-side-sider")
    assert "ant-layout-sider-collapsed" not in side_sider.get_attribute("class")
    side_trigger.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: "ant-layout-sider-collapsed" in dash_duo.find_element("#layout-side-sider").get_attribute("class")
    )

    custom_sider = dash_duo.find_element("#layout-custom-sider")
    assert "ant-layout-sider-collapsed" not in custom_sider.get_attribute("class")
    for menu_item in dash_duo.find_elements('[data-usage-demo-id="layout-custom-trigger"] .ant-menu-item'):
        menu_item.click()
        assert "ant-layout-sider-collapsed" not in custom_sider.get_attribute("class")

    dash_duo.find_element("#layout-custom-trigger-button").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: "ant-layout-sider-collapsed" in dash_duo.find_element("#layout-custom-sider").get_attribute("class")
    )

    assert_no_browser_errors(dash_duo)


def test_usage_color_picker_examples_render_and_emit_dash_state(dash_duo):
    def start_drag_and_assert_tracking(palette):
        handler = palette.find_element(By.CSS_SELECTOR, ".ant-color-picker-handler")
        ActionChains(dash_duo.driver).move_to_element(palette).click_and_hold().move_by_offset(-45, -28).perform()
        first_position = handler.rect
        ActionChains(dash_duo.driver).move_by_offset(35, 20).perform()
        WebDriverWait(dash_duo.driver, 5).until(
            lambda _: abs(handler.rect["x"] - first_position["x"]) > 10 or abs(handler.rect["y"] - first_position["y"]) > 10
        )

    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/color-picker")

    dash_duo.wait_for_contains_text("#usage-content", "最简单的颜色选择器", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 15)
    dash_duo.wait_for_contains_text('[data-usage-demo-id="color-picker-text-render"]', "自定义文本")
    dash_duo.wait_for_contains_text("#color-picker-state-output", "n_change_completes=None")

    continuous_trigger = dash_duo.find_element("#color-picker-controlled-change")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", continuous_trigger)
    continuous_trigger.click()
    continuous_palette = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-color-picker-palette") if element.is_displayed()),
            False,
        )
    )
    dash_duo.driver.execute_script("performance.clearResourceTimings();")
    start_drag_and_assert_tracking(continuous_palette)
    time.sleep(0.2)
    assert (
        dash_duo.driver.execute_script(
            """
        return performance.getEntriesByType('resource')
            .filter((entry) => entry.name.includes('_dash-update-component')).length;
        """
        )
        == 0
    )
    ActionChains(dash_duo.driver).release().perform()

    continuous_trigger.click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: (
            not any(element.is_displayed() for element in driver.find_elements(By.CSS_SELECTOR, ".ant-color-picker-palette"))
        )
    )
    complete_trigger = dash_duo.find_element("#color-picker-controlled-complete")
    complete_trigger.click()
    complete_palette = WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-color-picker-palette") if element.is_displayed()),
            False,
        )
    )
    dash_duo.driver.execute_script("performance.clearResourceTimings();")
    complete_color_block = complete_trigger.find_element(By.CSS_SELECTOR, ".ant-color-picker-color-block-inner")
    initial_complete_color = complete_color_block.value_of_css_property("background-color")
    start_drag_and_assert_tracking(complete_palette)
    assert complete_color_block.value_of_css_property("background-color") == initial_complete_color
    assert (
        dash_duo.driver.execute_script(
            """
        return performance.getEntriesByType('resource')
            .filter((entry) => entry.name.includes('_dash-update-component')).length;
        """
        )
        == 0
    )
    ActionChains(dash_duo.driver).release().perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _: complete_color_block.value_of_css_property("background-color") != initial_complete_color
    )
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.execute_script(
            """
            return performance.getEntriesByType('resource')
                .some((entry) => entry.name.includes('_dash-update-component'));
            """
        )
    )

    state_trigger = dash_duo.find_element("#color-picker-state")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", state_trigger)
    state_trigger.click()
    dash_duo.wait_for_contains_text("#color-picker-state-output", "open=True")
    assert_no_browser_errors(dash_duo)


def test_usage_overview_sections_have_vertical_spacing(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.wait_for_contains_text("#usage-content", "pip install dash-ant-design", timeout=30)

    assert (
        dash_duo.driver.execute_script("return getComputedStyle(document.querySelector('#usage-content section')).marginBottom")
        == "48px"
    )
    assert_no_browser_errors(dash_duo)


def test_usage_markdown_example_streams_sse_content(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/markdown")

    WebDriverWait(dash_duo.driver, 5).until(lambda _: not dash_duo.find_elements("[data-dash-loading]"))
    dash_duo.wait_for_contains_text("#markdown-basic-output", "Markdown 示例", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 4
    assert dash_duo.find_elements("#markdown-basic-output .x-markdown-light")

    dash_duo.find_element("#markdown-theme-mode .ant-segmented-item:nth-child(2)").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: dash_duo.find_elements("#markdown-theme-output .x-markdown-dark"))

    WebDriverWait(dash_duo.driver, 15).until(
        lambda _: "dash-antd-components" in dash_duo.find_element("#markdown-syntax-source").get_attribute("textContent")
    )
    dash_duo.wait_for_text_to_equal("#markdown-syntax-output h2", "Dash Ant Design", timeout=15)
    dash_duo.wait_for_contains_text("#markdown-syntax-output", "Dash UI component library", timeout=15)

    dash_duo.driver.execute_script('window.dash_clientside.set_props("markdown-syntax-demo", {value: "image"});')
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: dash_duo.find_elements('#markdown-syntax-output img[src="/assets/logo.svg"]')
    )

    dash_duo.driver.execute_script('window.dash_clientside.set_props("markdown-syntax-demo", {value: "emphasis"});')
    dash_duo.wait_for_text_to_equal("#markdown-syntax-output em strong", "粗斜体", timeout=10)

    dash_duo.driver.execute_script('window.dash_clientside.set_props("markdown-syntax-demo", {value: "inline-code"});')
    dash_duo.wait_for_text_to_equal("#markdown-syntax-output code", "uv add dash-antd-components", timeout=10)

    sse_button = dash_duo.find_element("#markdown-sse-start")
    dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", sse_button)
    sse_button.click()
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "ant-btn-loading" in sse_button.get_attribute("class"))
    dash_duo.wait_for_contains_text("#markdown-sse-start", "运行中...", timeout=5)
    dash_duo.wait_for_text_to_equal("#markdown-sse-output h1", "SSE 流式 Markdown", timeout=15)
    dash_duo.wait_for_contains_text("#markdown-sse-output", "第二段正在渲染", timeout=15)
    dash_duo.wait_for_contains_text("#markdown-sse-output pre code", "dac.EventSource", timeout=15)
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "ant-btn-loading" not in sse_button.get_attribute("class"))
    dash_duo.wait_for_text_to_equal("#markdown-sse-start", "开始", timeout=5)
    assert dash_duo.driver.execute_script(
        """
        const style = getComputedStyle(
            document.querySelector('#markdown-sse-output pre code')
        );
        return [style.paddingTop, style.paddingRight];
        """
    ) == ["12px", "16px"]
    assert dash_duo.find_elements("#markdown-sse-output pre code .token.string")

    dash_duo.find_element("#usage-language-trigger").click()
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _: dash_duo.find_element("#usage-language-trigger").get_attribute("aria-label") == "English / 中文"
    )
    english_sse_button = dash_duo.wait_for_element("#markdown-sse-start")
    dash_duo.wait_for_text_to_equal("#markdown-sse-start", "Start", timeout=10)
    dash_duo.driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        english_sse_button,
    )
    english_sse_button.click()
    dash_duo.wait_for_contains_text("#markdown-sse-start", "Running...", timeout=5)
    dash_duo.wait_for_text_to_equal(
        "#markdown-sse-output h1",
        "SSE streaming Markdown",
        timeout=15,
    )
    dash_duo.wait_for_text_to_equal("#markdown-sse-start", "Start", timeout=5)

    dash_duo.driver.execute_script(
        """
        const preferences = JSON.parse(
            localStorage.getItem("usage-preferences") || "{}"
        );
        localStorage.setItem(
            "usage-preferences",
            JSON.stringify({...preferences, theme: "dark", systemDark: true})
        );
        """
    )
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/examples/markdown-sse")
    standalone_output = dash_duo.wait_for_element(
        "#markdown-sse-output > .x-markdown",
        timeout=30,
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: dash_duo.driver.execute_script("return document.documentElement.classList.contains('dark');")
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "x-markdown-dark" in standalone_output.get_attribute("class"))
    standalone_theme = dash_duo.driver.execute_script(
        """
        const style = getComputedStyle(arguments[0]);
        return {
            className: arguments[0].className,
            color: style.color,
            backgroundColor: style.backgroundColor,
            textColor: style.getPropertyValue("--text-color")
        };
        """,
        standalone_output,
    )
    assert standalone_theme["color"] == "rgba(255, 255, 255, 0.85)", standalone_theme
    assert standalone_theme["backgroundColor"] == "rgb(20, 20, 20)", standalone_theme

    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/examples/markdown-theme")
    theme_segmented = dash_duo.wait_for_element("#markdown-theme-mode", timeout=30)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: dash_duo.find_elements("#markdown-theme-mode .ant-segmented-item:nth-child(2).ant-segmented-item-selected")
    )
    assert dash_duo.find_elements("#markdown-theme-output .x-markdown-dark")
    segmented_width, parent_width = dash_duo.driver.execute_script(
        """
        return [
            arguments[0].getBoundingClientRect().width,
            arguments[0].parentElement.getBoundingClientRect().width
        ];
        """,
        theme_segmented,
    )
    assert segmented_width < parent_width

    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/examples/markdown-streaming-syntax")
    syntax_output = dash_duo.wait_for_element(
        "#markdown-syntax-output > .x-markdown",
        timeout=30,
    )
    WebDriverWait(dash_duo.driver, 10).until(lambda _: "x-markdown-dark" in syntax_output.get_attribute("class"))
    dash_duo.wait_for_contains_text(
        "#markdown-syntax-output",
        "Dash Ant Design",
        timeout=15,
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: "ant-btn-loading" not in dash_duo.find_element("#markdown-syntax-rerender").get_attribute("class")
    )

    assert_no_browser_errors(dash_duo)


def test_usage_masonry_space_and_splitter_examples(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    base_url = dash_duo.server_url.rstrip("/")

    dash_duo.driver.get(f"{base_url}/components/masonry")
    dash_duo.wait_for_contains_text("#usage-content", "基础用法", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 5)
    dash_duo.wait_for_contains_text(
        '[data-usage-demo-id="masonry-basic"]',
        "I'm Special",
    )
    assert len(dash_duo.find_elements('[data-usage-demo-id="masonry-image"] .ant-masonry-item img')) == 16
    dynamic_selector = '[data-usage-demo-id="masonry-dynamic"] .ant-masonry'
    dash_duo.wait_for_contains_text("#masonry-items-output", '"items"')

    def masonry_items_state():
        return json.loads(dash_duo.find_element("#masonry-items-output").text)["items"]

    initial_items = len(dash_duo.find_elements(f"{dynamic_selector} .ant-masonry-item"))
    dash_duo.find_element("#masonry-add-item").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: len(dash_duo.find_elements(f"{dynamic_selector} .ant-masonry-item")) == initial_items + 1
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: len(masonry_items_state()) == initial_items + 1 and all("column" in item for item in masonry_items_state())
    )
    dash_duo.find_element("#masonry-add-item").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: len(dash_duo.find_elements(f"{dynamic_selector} .ant-masonry-item")) == initial_items + 2
    )
    dynamic_items = dash_duo.find_elements(f"{dynamic_selector} .ant-masonry-item")
    assert all(item.find_elements(By.CSS_SELECTOR, ".ant-btn") for item in dynamic_items)
    button_position = dash_duo.driver.execute_script(
        """
        const item = document.querySelector(arguments[0]);
        const card = item.querySelector(".ant-card");
        const button = item.querySelector(".ant-btn");
        const cardRect = card.getBoundingClientRect();
        const buttonRect = button.getBoundingClientRect();
        return {
            cardPosition: getComputedStyle(card).position,
            buttonPosition: getComputedStyle(button).position,
            topOffset: buttonRect.top - cardRect.top,
            rightOffset: cardRect.right - buttonRect.right,
        };
        """,
        f"{dynamic_selector} .ant-masonry-item",
    )
    assert button_position["cardPosition"] == "relative"
    assert button_position["buttonPosition"] == "absolute"
    assert 7 <= button_position["topOffset"] <= 10
    assert 7 <= button_position["rightOffset"] <= 10
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: len(masonry_items_state()) == initial_items + 2 and all("column" in item for item in masonry_items_state())
    )
    assert all({"key", "column", "data"} <= item.keys() for item in masonry_items_state())
    for expected_items in (initial_items + 1, initial_items):
        remove_button = dash_duo.find_element(f"{dynamic_selector} .ant-masonry-item .ant-btn")
        dash_duo.driver.execute_script(
            "arguments[0].scrollIntoView({block: 'center'});",
            remove_button,
        )
        remove_button.click()
        WebDriverWait(dash_duo.driver, 10).until(
            lambda _, expected=expected_items: len(dash_duo.find_elements(f"{dynamic_selector} .ant-masonry-item")) == expected
        )
    dash_duo.wait_for_contains_text("#masonry-items-output", '"items"')

    # A full items update must rebuild nested Dash component paths after each deletion.
    dash_duo.driver.refresh()
    dash_duo.wait_for_contains_text("#usage-content", "基础用法", timeout=30)
    WebDriverWait(dash_duo.driver, 30).until(lambda _: len(dash_duo.find_elements(f"{dynamic_selector} .ant-card")) == 15)

    def masonry_card_labels():
        return [card.text.splitlines()[0] for card in dash_duo.find_elements(f"{dynamic_selector} .ant-card")]

    def remove_masonry_card(label):
        card = next(
            card for card in dash_duo.find_elements(f"{dynamic_selector} .ant-card") if card.text.splitlines()[0] == str(label)
        )
        button = card.find_element(By.CSS_SELECTOR, ".ant-btn")
        dash_duo.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", button)
        button.click()
        WebDriverWait(dash_duo.driver, 10).until(lambda _: str(label) not in masonry_card_labels())

    for label in (1, 5, 9, 4, 8, 10, 11, 13, 14, 15):
        remove_masonry_card(label)

    assert set(masonry_card_labels()) == {"2", "3", "6", "7", "12"}
    assert_no_browser_errors(dash_duo, ignored_network_hosts=("images.unsplash.com",))

    dash_duo.driver.get(f"{base_url}/components/space")
    dash_duo.wait_for_contains_text("#usage-content", "基本用法", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 10
    assert len(dash_duo.find_elements("#space-size-control .ant-radio-wrapper")) == 4
    assert len(dash_duo.find_elements("#space-compact-demo > .ant-space-item > .ant-space-compact")) == 19
    assert len(dash_duo.find_elements("#space-compact-buttons-demo > .ant-space-item > .ant-space-compact")) == 3
    assert len(dash_duo.find_elements("#space-compact-vertical-demo > .ant-space-item > .ant-space-compact")) == 4
    dash_duo.find_element("#space-base-confirm-trigger").click()
    dash_duo.wait_for_contains_text(".ant-popconfirm-title", "确定删除此任务吗？")
    dash_duo.find_element(".ant-popconfirm .ant-btn-primary").click()
    dash_duo.wait_for_contains_text(".ant-message", "已确认，n_confirms: 1")
    dash_duo.find_element("#space-base-confirm-trigger").click()
    dash_duo.wait_for_contains_text(".ant-popconfirm-title", "确定删除此任务吗？")
    dash_duo.find_element(".ant-popconfirm .ant-btn-default").click()
    dash_duo.wait_for_contains_text(".ant-message", "已取消，n_cancels: 1")
    WebDriverWait(dash_duo.driver, 5).until(lambda _: not dash_duo.find_elements(".ant-message-notice"))
    time.sleep(2.5)
    assert not dash_duo.find_elements(".ant-message-notice")
    dash_duo.find_elements("#space-compact-buttons-demo .ant-dropdown-trigger")[0].click()
    dash_duo.wait_for_contains_text(".ant-dropdown", "Report")
    assert_no_browser_errors(dash_duo)

    dash_duo.driver.get(f"{base_url}/components/splitter")
    dash_duo.wait_for_contains_text("#usage-content", "基本用法", timeout=30)
    assert len(dash_duo.find_elements("#usage-content [data-usage-demo-id]")) == 12
    dash_duo.wait_for_contains_text("#splitter-events-output", '"sizes": [', timeout=30)
    dash_duo.wait_for_contains_text("#splitter-events-output", '"50%"')
    dash_duo.wait_for_contains_text("#splitter-events-output", '"collapsed": [')
    dash_duo.wait_for_contains_text("#splitter-events-output", '"resizes": 0')
    assert len(dash_duo.find_elements("#splitter-events .ant-splitter-panel")) == 2
    assert len(dash_duo.find_elements("#splitter-icon-mode .ant-radio-button-wrapper")) == 3
    assert dash_duo.find_elements("#splitter-customize .ant-splitter-bar-dragger-customize")

    event_dragger = dash_duo.find_element("#splitter-events .ant-splitter-bar-dragger")
    ActionChains(dash_duo.driver).double_click(event_dragger).perform()
    dash_duo.wait_for_contains_text("#splitter-events-output", '"doubleClicks": 1')
    ActionChains(dash_duo.driver).double_click(event_dragger).perform()
    dash_duo.wait_for_contains_text("#splitter-events-output", '"doubleClicks": 2')
    assert_no_browser_errors(dash_duo)


def test_splitter_controlled_behaviors(dash_duo):
    app = create_usage_app()
    dash_duo.start_server(app)
    dash_duo.driver.get(f"{dash_duo.server_url.rstrip('/')}/components/splitter")
    dash_duo.wait_for_contains_text("#usage-content", "基本用法", timeout=30)

    motion_switch = dash_duo.find_element("#splitter-motion-control")
    assert motion_switch.size["width"] < 200

    controlled_dragger = dash_duo.find_element("#splitter-control .ant-splitter-bar-dragger")
    controlled_switch = dash_duo.find_element("#splitter-control-enabled")
    controlled_switch.click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: controlled_dragger.get_attribute("aria-disabled") == "true")
    disabled_position = controlled_dragger.get_attribute("aria-valuenow")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(controlled_dragger, 80, 0).perform()
    assert controlled_dragger.get_attribute("aria-valuenow") == disabled_position

    controlled_switch.click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: controlled_dragger.get_attribute("aria-disabled") == "false")
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(controlled_dragger, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: controlled_dragger.get_attribute("aria-valuenow") != "50")
    dash_duo.find_element("#splitter-control-reset").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: controlled_dragger.get_attribute("aria-valuenow") == "50")

    icon_mode_false = dash_duo.find_elements("#splitter-icon-mode .ant-radio-button-wrapper")[2]
    dash_duo.driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        icon_mode_false,
    )
    icon_mode_false.click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda _: all(
            "ant-splitter-bar-collapse-bar-always-hidden" in element.get_attribute("class")
            for element in dash_duo.find_elements("#splitter-icon-display .ant-splitter-bar-collapse-bar")
        )
    )

    reset_dragger = dash_duo.find_element("#splitter-reset .ant-splitter-bar-dragger")
    dash_duo.driver.execute_script(
        "arguments[0].scrollIntoView({block: 'center'});",
        reset_dragger,
    )
    ActionChains(dash_duo.driver).drag_and_drop_by_offset(reset_dragger, 80, 0).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: reset_dragger.get_attribute("aria-valuenow") != "30")
    ActionChains(dash_duo.driver).double_click(reset_dragger).perform()
    WebDriverWait(dash_duo.driver, 10).until(lambda _: reset_dragger.get_attribute("aria-valuenow") == "30")

    panel_titles = "#splitter-control .ant-splitter-panel .ant-typography"
    assert [element.text for element in dash_duo.find_elements(panel_titles)] == [
        "第一面板",
        "第二面板",
    ]
    dash_duo.find_element("#usage-language-trigger").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: (
            driver.execute_script(
                """
            return Array.from(
                document.querySelectorAll(
                    "#splitter-control .ant-splitter-panel .ant-typography"
                )
            ).map((element) => element.textContent);
            """
            )
            == ["First", "Second"]
        )
    )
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
