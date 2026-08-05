import json
import time
from pathlib import Path

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac

from .component_cases import ASSETS_FOLDER, component_id, make_case

COMPONENT_NAMES = list(dac.__all__)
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


def test_theme_token_only_returns_selected_keys(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        [
            dac.ThemeToken(
                id="selected-theme-token",
                tokenKeys=["colorPrimary", "borderRadius", "unknownToken"],
            ),
            html.Pre(id="selected-theme-token-output"),
        ]
    )

    @app.callback(Output("selected-theme-token-output", "children"), Input("selected-theme-token", "token"))
    def show_selected_token(token):
        return json.dumps(token or {}, sort_keys=True)

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda _driver: dash_duo.find_element("#selected-theme-token-output").text not in ("", "{}"),
    )

    token = json.loads(dash_duo.find_element("#selected-theme-token-output").text)
    assert set(token) == {"borderRadius", "colorPrimary"}
    assert dash_duo.get_logs() == []


def test_markdown_renders_from_async_chunk_with_theme_and_sanitization(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Markdown(
        content=(
            "# Markdown heading\n\n"
            "| Name | Value |\n"
            "| --- | --- |\n"
            "| Safe | Rendered |\n\n"
            "<script>window.markdownScriptExecuted = true;</script>"
        ),
        id="markdown",
        className="x-markdown-dark",
        **{"data-testid": "markdown"},
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#markdown h1", "Markdown heading", timeout=30)
    dash_duo.wait_for_text_to_equal("#markdown tbody td", "Safe", timeout=30)

    assert dash_duo.find_element("#markdown").get_attribute("data-testid") == "markdown"
    assert "x-markdown-dark" in dash_duo.find_element("#markdown > div").get_attribute("class")
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, "#markdown script")
    assert dash_duo.driver.execute_script("return window.markdownScriptExecuted === true;") is False
    resources = dash_duo.driver.execute_script("return performance.getEntriesByType('resource').map((entry) => entry.name);")
    assert any("async-markdown.js" in name for name in resources)
    assert dash_duo.get_logs() == []


def test_table_summary_async_components_preserve_valid_table_nesting(dash_duo):
    app = Dash(__name__)
    app.layout = dac.Table(
        columns=[{"title": "Value", "dataIndex": "value"}],
        dataSource=[{"key": "one", "value": "One"}],
        pagination=False,
        summary=dac.TableSummary(
            dac.TableSummaryRow(
                dac.TableSummaryCell("Total", index=0),
            ),
        ),
    )

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("tfoot td", "Total", timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    assert browser_logs == [], "table summary lazy fallbacks must not inject invalid DOM elements"


def test_icon_variants_load_independent_async_chunks(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Icon(id="icon-outlined", icon="SmileOutlined"),
            html.Button("Load more variants", id="load-icon-variants"),
            html.Div(id="lazy-icon-variants"),
        ]
    )

    @app.callback(Output("lazy-icon-variants", "children"), Input("load-icon-variants", "n_clicks"))
    def load_icon_variants(n_clicks):
        if not n_clicks:
            return None
        return [
            dac.Icon(id="icon-filled", icon="HeartFilled"),
            dac.Icon(id="icon-twotone", icon="SmileTwoTone"),
            dac.Icon(icon="MissingOutlined"),
        ]

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#icon-outlined.anticon-smile", timeout=30)

    initial_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert any("async-outlined-icon.js" in name for name in initial_resources)
    assert all("async-filled-icon.js" not in name for name in initial_resources)
    assert all("async-twotone-icon.js" not in name for name in initial_resources)
    assert all(not name.endswith("/async-icon.js") for name in initial_resources)

    dash_duo.find_element("#load-icon-variants").click()
    dash_duo.wait_for_element("#icon-filled.anticon-heart", timeout=30)
    dash_duo.wait_for_element("#icon-twotone.anticon-smile", timeout=30)
    dash_duo.wait_for_element('[data-dac-missing-icon="MissingOutlined"]', timeout=30)

    loaded_resources = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').map((entry) => entry.name);"
    )
    assert any("async-filled-icon.js" in name for name in loaded_resources)
    assert any("async-twotone-icon.js" in name for name in loaded_resources)
    assert dash_duo.get_logs() == []


def test_compound_navigation_nodes_do_not_forward_internal_event_keys(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.Menu(
                [
                    dac.MenuItemGroup(
                        dac.MenuItem("Grouped item", key="grouped-item"),
                        title="Group",
                    ),
                    dac.SubMenu(
                        dac.MenuItem("Submenu item", key="submenu-item"),
                        key="submenu",
                        title="Submenu",
                    ),
                ],
                mode="inline",
            ),
            make_case("TreeNode"),
            make_case("TreeSelectNode"),
        ]
    )

    dash_duo.start_server(app, debug=True, use_reloader=False, dev_tools_hot_reload=False)
    dash_duo.wait_for_text_to_equal(".ant-menu-item-group-title", "Group", timeout=30)

    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    if browser_logs:
        print("\n".join(log["message"] for log in browser_logs))
    event_key_logs = [log for log in browser_logs if "eventKey" in log["message"]]
    assert event_key_logs == [], "rc-menu and rc-tree internal eventKey props must not reach native DOM nodes"


def test_date_picker_and_range_picker_render_all_picker_modes(dash_duo):
    picker_types = ["date", "month", "week", "year", "quarter"]
    picker_values = {
        "date": "2026-07-23",
        "month": "2026-07",
        "week": "2026-30周",
        "year": "2026",
        "quarter": "2026-Q3",
    }
    app = Dash(__name__)
    app.layout = html.Div(
        [dac.DatePicker(id=f"date-{picker}", picker=picker, value=picker_values[picker]) for picker in picker_types]
        + [
            dac.DateRangePicker(
                id=f"date-range-{picker}",
                picker=picker,
                value=[picker_values[picker], picker_values[picker]],
            )
            for picker in picker_types
        ]
    )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-picker")) == 10,
    )

    input_values = [
        element.get_attribute("value") for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")
    ]
    assert "Invalid Date" not in input_values
    assert input_values.count("2026-30周") == 3
    assert input_values.count("2026-Q3") == 3, input_values

    for picker in ("week", "quarter"):
        dash_duo.find_element(f"#date-{picker}").click()
        popup = WebDriverWait(dash_duo.driver, 5).until(
            lambda driver, picker=picker: next(
                (
                    element
                    for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown")
                    if element.is_displayed() and element.find_elements(By.CSS_SELECTOR, f".ant-picker-{picker}-panel")
                ),
                False,
            ),
        )
        selectable_cells = popup.find_elements(
            By.CSS_SELECTOR,
            ".ant-picker-cell-in-view:not(.ant-picker-cell-disabled)",
        )
        selectable_cells[-1].find_element(By.CSS_SELECTOR, ".ant-picker-cell-inner").click()
        WebDriverWait(dash_duo.driver, 5).until(
            lambda _driver, picker=picker: (
                dash_duo.find_element(f"#date-{picker}").get_attribute("value") not in ("", "Invalid Date")
            ),
        )

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_date_picker_locale_defaults_and_config_provider_override(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DatePicker(id="locale-default-date", picker="week", value="2026-30周"),
            dac.DateRangePicker(
                id="locale-default-range",
                picker="week",
                value=["2026-30周", "2026-31周"],
            ),
            dac.ConfigProvider(
                html.Div(
                    [
                        dac.DatePicker(id="locale-en-date", picker="week", value="2026-30th"),
                        dac.DateRangePicker(
                            id="locale-en-range",
                            picker="week",
                            value=["2026-30th", "2026-31st"],
                        ),
                    ]
                ),
                locale="en-us",
            ),
        ]
    )

    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: len(driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")) == 6,
    )

    input_values = [
        element.get_attribute("value") for element in dash_duo.driver.find_elements(By.CSS_SELECTOR, ".ant-picker-input input")
    ]
    assert input_values == [
        "2026-30周",
        "2026-30周",
        "2026-31周",
        "2026-30th",
        "2026-30th",
        "2026-31st",
    ]

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_auto_complete_named_functions_and_boolean_search_button_render(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.AutoComplete(
                id="named-filter-auto-complete",
                options=[
                    {"value": "Burns Bay Road"},
                    {"value": "Downing Street"},
                ],
                showSearch={"filterOption": {"function": "autoComplete.caseInsensitive"}},
                styles={"function": "autoComplete.semanticStyles"},
                variant="filled",
                style={"width": 200},
            ),
            dac.SearchInput(id="boolean-search-button", enterButton=True),
            dac.AutoComplete(
                dac.TextAreaInput(
                    id="custom-auto-complete-textarea",
                    className="custom",
                    placeholder="input here",
                    style={"height": 50},
                ),
                id="custom-auto-complete",
                options=[],
                style={"width": 200},
            ),
            dac.AutoComplete(
                dac.SearchInput(
                    id="certain-category-input",
                    size="large",
                    placeholder="input here",
                ),
                id="certain-category-auto-complete",
                options=[
                    {
                        "label": "Libraries",
                        "options": [
                            {"value": "AntDesign", "label": "AntDesign"},
                            {"value": "AntDesign UI", "label": "AntDesign UI"},
                        ],
                    }
                ],
                popupMatchSelectWidth=500,
                style={"width": 250},
            ),
            dac.AutoComplete(
                dac.SearchInput(
                    id="matching-popup-input",
                    size="large",
                    placeholder="input here",
                ),
                id="matching-popup-auto-complete",
                options=[{"value": "matching width", "label": "matching width"}],
                popupMatchSelectWidth=True,
                style={"width": 300, "maxWidth": "100%"},
            ),
        ]
    )

    @app.callback(
        Output("certain-category-input", "value"),
        Input("certain-category-auto-complete", "selectedValue"),
        prevent_initial_call=True,
    )
    def sync_certain_category_value(selected_value):
        return selected_value

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#react-entry-point", timeout=30)
    time.sleep(1)
    browser_logs = dash_duo.get_logs()
    assert browser_logs == [], "\n".join(log["message"] for log in browser_logs)

    dash_duo.wait_for_element("#boolean-search-button", timeout=30)
    custom_textarea = dash_duo.wait_for_element("#custom-auto-complete-textarea", timeout=30)
    custom_textarea.click()
    custom_input_styles = dash_duo.driver.execute_script(
        """
        const textarea = arguments[0];
        const select = textarea.closest(".ant-select");
        return {
            textareaRect: textarea.getBoundingClientRect().toJSON(),
            selectRect: select.getBoundingClientRect().toJSON(),
            selectBoxShadow: getComputedStyle(select).boxShadow,
        };
        """,
        custom_textarea,
    )
    assert custom_input_styles["textareaRect"]["width"] == custom_input_styles["selectRect"]["width"] == 200
    assert custom_input_styles["textareaRect"]["height"] == custom_input_styles["selectRect"]["height"] == 50
    assert custom_input_styles["selectBoxShadow"] == "none"

    dash_duo.find_element("#named-filter-auto-complete").send_keys("burns")
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: any(
            "Burns Bay Road" in element.text for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
        ),
    )

    certain_input = dash_duo.find_element("#certain-category-input")
    certain_input.click()
    certain_option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
                if element.is_displayed() and element.text == "AntDesign"
            ),
            False,
        ),
    )
    certain_option.click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: dash_duo.find_element("#certain-category-input").get_attribute("value") == "AntDesign",
    )

    matching_input = dash_duo.find_element("#matching-popup-input")
    matching_input.click()
    matching_popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-select-dropdown")
                if element.is_displayed() and "matching width" in element.text
            ),
            False,
        ),
    )
    matching_widths = dash_duo.driver.execute_script(
        """
        return [
            arguments[0].closest(".ant-input-search").getBoundingClientRect().width,
            arguments[1].getBoundingClientRect().width,
        ];
        """,
        matching_input,
        matching_popup,
    )
    assert abs(matching_widths[0] - matching_widths[1]) <= 1
    assert dash_duo.get_logs() == []


def test_cascader_named_functions_custom_trigger_and_dash_state(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    options = [
        {
            "value": "zhejiang",
            "label": "Zhejiang",
            "children": [
                {
                    "value": "hangzhou",
                    "label": "Hangzhou",
                    "children": [{"value": "xihu", "label": "West Lake"}],
                }
            ],
        }
    ]
    app.layout = html.Div(
        [
            dac.Cascader(
                id="function-cascader",
                options=options,
                allowClear={"clearIcon": dac.Icon(icon="CloseCircleOutlined")},
                showSearch={
                    "filter": {"function": "cascader.filter"},
                    "searchIcon": dac.Icon(icon="SearchOutlined"),
                },
                styles={"function": "cascader.semanticStyles"},
                variant="filled",
                searchValue="",
                selectedOptions=[],
                n_changes=0,
                n_searches=0,
                style={"width": 240},
            ),
            dac.Cascader(
                dac.Link("Change city", id="custom-cascader-trigger-link"),
                id="custom-cascader-trigger",
                options=[{**options[0], "label": dac.Text("Zhejiang")}],
                selectedOptions=[],
            ),
            dac.Cascader(
                id="multiple-cascader",
                options=options,
                multiple=True,
                showSearch=True,
                selectedOptions=[],
                style={"width": 240},
            ),
            html.Div(
                dac.CascaderPanel(
                    id="multiple-cascader-panel",
                    options=options,
                    multiple=True,
                    selectedOptions=[],
                ),
                id="multiple-cascader-panel-container",
            ),
            html.Pre(id="cascader-render-state"),
            html.Pre(id="multiple-cascader-render-state"),
            html.Pre(id="multiple-cascader-panel-render-state"),
        ]
    )

    @app.callback(
        Output("cascader-render-state", "children"),
        Input("function-cascader", "value"),
        Input("function-cascader", "selectedOptions"),
        Input("function-cascader", "n_changes"),
    )
    def show_state(value, selected_options, n_changes):
        return json.dumps(
            {
                "value": value,
                "selectedOptions": selected_options,
                "n_changes": n_changes,
            }
        )

    @app.callback(
        Output("multiple-cascader-render-state", "children"),
        Input("multiple-cascader", "selectedOptions"),
    )
    def show_multiple_state(selected_options):
        return json.dumps(selected_options)

    @app.callback(
        Output("multiple-cascader-panel-render-state", "children"),
        Input("multiple-cascader-panel", "selectedOptions"),
    )
    def show_multiple_panel_state(selected_options):
        return json.dumps(selected_options)

    dash_duo.start_server(app)
    cascader = dash_duo.wait_for_element("#function-cascader", timeout=30)
    cascader.click()
    cascader.send_keys("west")
    option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menu-item")
                if element.is_displayed() and "West Lake" in element.text
            ),
            False,
        )
    )
    option.click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: '"value": ["zhejiang", "hangzhou", "xihu"]' in driver.find_element(By.ID, "cascader-render-state").text
    )
    state = json.loads(dash_duo.find_element("#cascader-render-state").text)
    assert state["n_changes"] == 1
    assert [option["value"] for option in state["selectedOptions"]] == [
        "zhejiang",
        "hangzhou",
        "xihu",
    ]

    multiple_cascader = dash_duo.find_element("#multiple-cascader")
    multiple_cascader.click()
    multiple_cascader.send_keys("west")
    multiple_option = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (
                element
                for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menu-item")
                if element.is_displayed() and "West Lake" in element.text
            ),
            False,
        )
    )
    multiple_option.find_element(By.CSS_SELECTOR, ".ant-cascader-checkbox").click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.find_element(By.ID, "multiple-cascader-render-state").text not in {"", "[]"}
    )
    multiple_state = json.loads(dash_duo.find_element("#multiple-cascader-render-state").text)
    assert [[option["value"] for option in path] for path in multiple_state] == [["zhejiang"]]

    panel = dash_duo.find_element("#multiple-cascader-panel-container")
    panel.find_element(By.CSS_SELECTOR, ".ant-cascader-checkbox").click()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.find_element(By.ID, "multiple-cascader-panel-render-state").text not in {"", "[]"}
    )
    panel_state = json.loads(dash_duo.find_element("#multiple-cascader-panel-render-state").text)
    assert [[option["value"] for option in path] for path in panel_state] == [["zhejiang"]]

    dash_duo.find_element("#custom-cascader-trigger-link").click()
    browser_logs = dash_duo.get_logs()
    assert browser_logs == [], "\n".join(log["message"] for log in browser_logs)
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: any(
            element.is_displayed() and "Zhejiang" in element.text
            for element in driver.find_elements(By.CSS_SELECTOR, ".ant-cascader-menus")
        )
    )


def test_date_picker_function_format_and_extra_footer(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.DatePicker(
                id="custom-format-date",
                value="2015-01-01",
                format={"function": "datePicker.customFormat"},
                renderExtraFooter={"function": "datePicker.renderExtraFooter"},
            ),
            dac.DatePicker(
                id="format-list-date",
                value="01/01/2015",
                format=["DD/MM/YYYY", "DD/MM/YY", "DD-MM-YYYY", "DD-MM-YY"],
            ),
            html.Div(
                [
                    dac.DatePicker(
                        disabledDate={"function": "datePicker.disablePastDate"},
                        disabledTime={"function": "datePicker.disabledDateTime"},
                    ),
                    dac.DatePicker(
                        picker="month",
                        disabledDate={"function": "datePicker.disablePastMonth"},
                    ),
                    dac.DateRangePicker(
                        disabledDate={"function": "datePicker.disablePastDate"},
                        disabledTime={"function": "datePicker.disabledRangeTime"},
                    ),
                    dac.DateRangePicker(
                        disabledDate={"function": "datePicker.disabled7Days"},
                    ),
                    dac.DateRangePicker(
                        picker="month",
                        disabledDate={"function": "datePicker.disabled6Months"},
                    ),
                    dac.DatePicker(
                        classNames={"function": "datePicker.semanticClassNames"},
                        styles={"function": "datePicker.semanticStyles"},
                    ),
                ],
                style={"display": "none"},
            ),
            html.Pre(id="custom-format-value"),
        ]
    )

    @app.callback(Output("custom-format-value", "children"), Input("custom-format-date", "value"))
    def show_custom_format_value(value):
        return value

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#custom-format-value", "2015-01-01", timeout=30)
    assert dash_duo.find_element("#custom-format-date").get_attribute("value") == "custom format: 2015/01/01"
    assert dash_duo.find_element("#format-list-date").get_attribute("value") == "01/01/2015"

    dash_duo.find_element("#custom-format-date").click()
    popup = WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: next(
            (element for element in driver.find_elements(By.CSS_SELECTOR, ".ant-picker-dropdown") if element.is_displayed()),
            False,
        ),
    )
    footer_text = popup.find_element(By.CSS_SELECTOR, ".ant-picker-footer-extra .ant-typography")
    assert footer_text.text == "额外的页脚内容"
    assert "ant-typography-secondary" in footer_text.get_attribute("class")
    cells = popup.find_elements(By.CSS_SELECTOR, ".ant-picker-cell-in-view .ant-picker-cell-inner")
    cells[-1].click()

    WebDriverWait(dash_duo.driver, 5).until(
        lambda _driver: dash_duo.find_element("#custom-format-value").text != "2015-01-01",
    )
    callback_value = dash_duo.find_element("#custom-format-value").text
    assert callback_value.startswith("2015-")
    assert not callback_value.startswith("custom format:")
    assert dash_duo.find_element("#custom-format-date").get_attribute("value").startswith("custom format: 2015/")

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_button_defaults_global_config_and_semantic_functions(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS_FOLDER)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Button("按钮", id="global-button"),
                dac.Button(
                    "Styled",
                    id="function-button",
                    classNames={"function": "testButtonClassNames"},
                    styles={"function": "testButtonStyles"},
                ),
                dac.Button("Solid", id="solid-button", variant="solid"),
                dac.Button("Loading", id="global-loading-button", loading=True),
            ]
        ),
        button={
            "autoInsertSpace": False,
            "shape": "round",
            "loadingIcon": dac.Icon(icon="SmileOutlined"),
        },
    )

    dash_duo.start_server(app)
    global_button = dash_duo.wait_for_element("#global-button", timeout=30)
    assert "ant-btn-default" in global_button.get_attribute("class")
    assert "ant-btn-round" in global_button.get_attribute("class")
    assert "ant-btn-two-chinese-chars" not in global_button.get_attribute("class")

    function_button = dash_duo.find_element("#function-button")
    assert "test-button-function-root" in function_button.get_attribute("class")
    assert function_button.value_of_css_property("border-radius") == "17px"
    assert function_button.find_element(By.CSS_SELECTOR, ".test-button-function-content").text == "Styled"

    solid_button = dash_duo.find_element("#solid-button")
    assert "ant-btn-color-primary" in solid_button.get_attribute("class")
    assert "ant-btn-variant-solid" in solid_button.get_attribute("class")

    dash_duo.wait_for_element("#global-loading-button .anticon-smile", timeout=30)

    time.sleep(0.2)
    assert dash_duo.get_logs() == []


def test_config_provider_applies_theme_size_disabled_and_direction(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ConfigProvider(
                dac.Button("Themed", id="config-themed-button", type="primary"),
                theme={
                    "algorithm": ["dark", "compact"],
                    "token": {"colorPrimary": "#00b96b"},
                },
            ),
            dac.ConfigProvider(
                dac.Button("Configured", id="config-context-button"),
                componentDisabled=True,
                componentSize="large",
                direction="rtl",
            ),
        ]
    )

    dash_duo.start_server(app)
    themed_button = dash_duo.wait_for_element("#config-themed-button", timeout=30)
    context_button = dash_duo.wait_for_element("#config-context-button", timeout=30)

    themed_color = themed_button.value_of_css_property("background-color")
    assert themed_color == "rgba(3, 160, 94, 1)"
    assert themed_button.size["height"] < context_button.size["height"]
    assert context_button.get_attribute("disabled") == "true"
    assert "ant-btn-lg" in context_button.get_attribute("class")
    assert "ant-btn-rtl" in context_button.get_attribute("class")
    assert dash_duo.get_logs() == []


def test_happy_provider_applies_button_interaction_effect(dash_duo):
    app = Dash(__name__)
    app.layout = dac.HappyProvider(dac.Button("Happy Work", id="happy-work-button", type="primary"))

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element("#happy-work-button", timeout=30)
    button.click()

    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.execute_script(
            "return Array.from(arguments[0].attributes).some(a => a.name.startsWith('data-happy-wave-target-'));",
            button,
        )
    )
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, ".happy-wave")
    )

    time.sleep(0.7)
    assert dash_duo.get_logs() == []


def test_config_provider_supports_custom_wave_effects(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.ConfigProvider(
                dac.Button("Disabled", id="wave-disabled", type="primary"),
                wave={"disabled": True},
            ),
            dac.ConfigProvider(
                dac.Button("Inset", id="wave-inset", type="primary"),
                wave={"showEffect": {"function": "wave.showInsetEffect"}},
            ),
            dac.ConfigProvider(
                dac.Button("Shake", id="wave-shake", type="primary"),
                wave={"showEffect": {"function": "wave.showShakeEffect"}},
            ),
        ]
    )

    dash_duo.start_server(app)

    disabled_button = dash_duo.wait_for_element("#wave-disabled", timeout=30)
    disabled_button.click()
    assert not disabled_button.find_elements(By.CSS_SELECTOR, ".dash-ant-wave-inset-holder")

    inset_button = dash_duo.find_element("#wave-inset")
    inset_button.click()
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, "#wave-inset .dash-ant-wave-inset-dot")
    )

    shake_button = dash_duo.find_element("#wave-shake")
    shake_button.click()
    WebDriverWait(dash_duo.driver, 3, poll_frequency=0.02).until(
        lambda driver: "rotate(" in (driver.find_element(By.ID, "wave-shake").get_attribute("style") or "")
    )

    time.sleep(1.3)
    assert not inset_button.find_elements(By.CSS_SELECTOR, ".dash-ant-wave-inset-holder")
    assert shake_button.value_of_css_property("transform") == "none"
    assert dash_duo.get_logs() == []


def test_divider_defaults_and_semantic_function_references_render(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.Divider("Default", id="divider-default"),
            dac.Divider(
                "Class function",
                id="divider-class-function",
                titlePlacement="start",
                classNames={"function": "divider.classNames"},
            ),
            dac.Divider(
                "Style function",
                id="divider-style-function",
                size="small",
                styles={"function": "divider.styles"},
            ),
            dac.Divider(id="divider-vertical", vertical=True),
        ]
    )

    dash_duo.start_server(app)
    default = dash_duo.wait_for_element("#divider-default", timeout=30)
    class_function = dash_duo.wait_for_element("#divider-class-function", timeout=30)
    style_function = dash_duo.wait_for_element("#divider-style-function", timeout=30)
    vertical = dash_duo.wait_for_element("#divider-vertical", timeout=30)

    assert "ant-divider-plain" not in default.get_attribute("class")
    assert "!border-blue-500" in class_function.get_attribute("class")
    assert style_function.value_of_css_property("opacity") == "0.6"
    assert "ant-divider-vertical" in vertical.get_attribute("class")
    assert dash_duo.get_logs() == []


def test_flex_global_vertical_orientation_and_css_gap_render(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Flex([html.Span("One"), html.Span("Two")], id="flex-global"),
                dac.Flex(
                    [html.Span("One"), html.Span("Two")],
                    id="flex-horizontal",
                    orientation="horizontal",
                ),
                dac.Flex(
                    [html.Span("One"), html.Span("Two")],
                    id="flex-css-gap",
                    gap="2rem",
                    component="section",
                ),
            ]
        ),
        flex={"vertical": True},
    )

    dash_duo.start_server(app)
    global_flex = dash_duo.wait_for_element("#flex-global", timeout=30)
    horizontal = dash_duo.wait_for_element("#flex-horizontal", timeout=30)
    css_gap = dash_duo.wait_for_element("#flex-css-gap", timeout=30)

    assert "ant-flex-vertical" in global_flex.get_attribute("class")
    assert "ant-flex-vertical" not in horizontal.get_attribute("class")
    assert css_gap.tag_name == "section"
    assert css_gap.value_of_css_property("gap") == "32px"
    assert dash_duo.get_logs() == []


def test_button_named_onclick_function_can_download_browser_content(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = dac.Button(
        "Download",
        id="js-download-trigger",
        onClick={
            "function": "button.downloadText",
            "options": {"filename": "browser-example.txt", "content": "Generated in browser"},
        },
    )

    dash_duo.start_server(app)
    dash_duo.driver.execute_script(
        """
        window.__dashAntdDownload = null;
        HTMLAnchorElement.prototype.click = function () {
            window.__dashAntdDownload = { filename: this.download, href: this.href };
        };
        """
    )
    dash_duo.wait_for_element("#js-download-trigger", timeout=30).click()
    WebDriverWait(dash_duo.driver, 3).until(
        lambda driver: (
            driver.execute_script("return window.__dashAntdDownload && window.__dashAntdDownload.filename;")
            == "browser-example.txt"
        )
    )
    assert dash_duo.get_logs() == []


def test_button_named_onclick_function_can_open_native_share(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.Button(
                "Share",
                id="js-share-trigger",
                onClick={
                    "function": "button.shareCurrentPage",
                    "options": {
                        "title": "Dash Ant Design",
                        "text": "Dash components powered by Ant Design",
                    },
                },
            ),
            html.Div(id="js-share-click-count"),
        ]
    )

    @app.callback(Output("js-share-click-count", "children"), Input("js-share-trigger", "n_clicks"))
    def show_share_clicks(n_clicks):
        return str(n_clicks or 0)

    dash_duo.start_server(app)
    dash_duo.driver.execute_script(
        """
        window.__dashAntdShare = null;
        Object.defineProperty(window.navigator, "share", {
            configurable: true,
            value: function (data) {
                window.__dashAntdShare = data;
                return Promise.resolve();
            }
        });
        """
    )
    dash_duo.wait_for_element("#js-share-trigger", timeout=30).click()
    dash_duo.wait_for_text_to_equal("#js-share-click-count", "1", timeout=3)
    WebDriverWait(dash_duo.driver, 3).until(
        lambda driver: (
            driver.execute_script("return window.__dashAntdShare && window.__dashAntdShare.title;") == "Dash Ant Design"
        )
    )
    shared = dash_duo.driver.execute_script("return window.__dashAntdShare;")
    assert shared["text"] == "Dash components powered by Ant Design"
    assert shared["url"].startswith("http://localhost:")
    assert dash_duo.get_logs() == []


def test_color_picker_switching_to_gradient_keeps_structured_dash_value(dash_duo):
    app = Dash(__name__)
    gradient = [
        {"color": "rgb(16, 142, 233)", "percent": 0},
        {"color": "rgb(135, 208, 104)", "percent": 100},
    ]
    app.layout = html.Div(
        [
            dac.ColorPicker(
                id="color-picker-gradient-mode",
                defaultValue=gradient,
                mode=["single", "gradient"],
                allowClear=True,
                showText=True,
            ),
            html.Pre(id="color-picker-gradient-value"),
        ]
    )

    @app.callback(
        Output("color-picker-gradient-value", "children"),
        Input("color-picker-gradient-mode", "value"),
    )
    def show_gradient_value(value):
        return json.dumps(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#color-picker-gradient-mode", timeout=30).click()
    dash_duo.wait_for_element(".ant-segmented-item", timeout=10)
    mode_items = dash_duo.find_elements(".ant-segmented-item")
    assert len(mode_items) == 2
    mode_items[0].click()
    dash_duo.wait_for_contains_text("#color-picker-gradient-value", "rgb")
    mode_items = dash_duo.find_elements(".ant-segmented-item")
    mode_items[-1].click()
    dash_duo.wait_for_contains_text("#color-picker-gradient-value", '"percent": 100')
    value = json.loads(dash_duo.wait_for_element("#color-picker-gradient-value").text)
    assert value == [
        {"color": "rgb(16,142,233)", "percent": 0},
        {"color": "rgb(135,208,104)", "percent": 100},
    ]
    assert dash_duo.get_logs() == []


def test_color_picker_clear_emits_none_instead_of_transparent_black(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.ColorPicker(id="color-picker-clear-value", value="#1677ff", allowClear=True),
            html.Pre(id="color-picker-cleared-output"),
        ]
    )

    @app.callback(
        Output("color-picker-cleared-output", "children"),
        Input("color-picker-clear-value", "value"),
    )
    def show_cleared_value(value):
        return json.dumps(value)

    dash_duo.start_server(app)
    dash_duo.wait_for_element("#color-picker-clear-value", timeout=30).click()
    dash_duo.wait_for_element('[aria-label="Clear color"]', timeout=10).click()
    dash_duo.wait_for_text_to_equal("#color-picker-cleared-output", "null")
    assert dash_duo.get_logs() == []


def test_color_picker_named_renderers_and_dash_state_events(dash_duo):
    app = Dash(__name__, assets_folder=str(Path(__file__).parents[1] / "assets"))
    app.layout = html.Div(
        [
            dac.ColorPicker(
                id="color-picker-events",
                value="#1677ff",
                open=False,
                showText={"function": "colorPicker.customText"},
                panelRender={"function": "colorPicker.titlePanelRender"},
                presets=[{"label": "Recommended", "colors": ["#52c41a"]}],
                completeValue="#1677ff",
                n_changes=0,
                n_change_completes=0,
            ),
            dac.ColorPicker(
                id="color-picker-horizontal-panel",
                defaultValue="#1677ff",
                styles={"popupOverlayInner": {"width": 480}},
                presets=[
                    {"label": "primary", "key": "primary", "colors": ["#1677ff"]},
                    {"label": "red", "key": "red", "colors": ["#f5222d"]},
                ],
                panelRender={"function": "colorPicker.horizontalPanelRender"},
            ),
            html.Pre(id="color-picker-events-output"),
        ]
    )

    @app.callback(
        Output("color-picker-events-output", "children"),
        Input("color-picker-events", "value"),
        Input("color-picker-events", "completeValue"),
        Input("color-picker-events", "open"),
        Input("color-picker-events", "n_changes"),
        Input("color-picker-events", "n_change_completes"),
    )
    def show_color_picker_events(value, complete_value, open_, n_changes, n_change_completes):
        return json.dumps(
            {
                "value": value,
                "completeValue": complete_value,
                "open": open_,
                "n_changes": n_changes,
                "n_change_completes": n_change_completes,
            }
        )

    dash_duo.start_server(app)
    trigger = dash_duo.wait_for_element("#color-picker-events", timeout=30)
    assert "自定义文本" in trigger.text
    trigger.click()
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"open": true')
    dash_duo.wait_for_contains_text("body", "颜色选择器")
    dash_duo.wait_for_element(".ant-color-picker-presets-color", timeout=10).click()
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"value": "rgb(82,196,26)"')
    dash_duo.wait_for_contains_text("#color-picker-events-output", '"n_change_completes": 1')
    dash_duo.wait_for_element("#color-picker-horizontal-panel", timeout=10).click()
    dash_duo.wait_for_contains_text("body", "primary")
    dash_duo.wait_for_contains_text("body", "red")
    dash_duo.wait_for_element('[role="separator"]', timeout=10)
    assert dash_duo.driver.execute_script(
        """
        let node = document.querySelector('[role="separator"]');
        let maxWidth = 0;
        while (node && node !== document.body) {
            maxWidth = Math.max(maxWidth, node.getBoundingClientRect().width);
            node = node.parentElement;
        }
        return maxWidth > 400;
        """
    )
    assert dash_duo.get_logs() == []
