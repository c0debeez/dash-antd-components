"""Ant Design 6.7 props, Dash slots and callback state on React 18."""

import json

from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_antd_670_slots_and_state(dash_duo, tmp_path):
    (tmp_path / "callbacks.js").write_text(
        """window.dashAntdFunctions = {upgrade: {
            suffix: function (state) { return {namespace: 'dash_html_components', type: 'Span',
                props: {children: state.open ? 'Opened' : 'Closed'}}; },
            expanded: function (row) { return row.name + ' details'; },
            key: function (item, index) { return index; }
        }};""",
        encoding="utf-8",
    )
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.InputNumber(id="clear-number", value=42, n_clear=0, allowClear={"tabIndex": -1}),
                html.Pre(id="clear-state"),
                dac.Select(
                    id="suffix-select",
                    options=[{"label": "One", "value": 1}],
                    suffix={"function": "upgrade.suffix"},
                    style={"width": 180},
                ),
                dac.AutoComplete(id="suffix-auto", suffix=html.Span("AUTO")),
                dac.Cascader(
                    id="suffix-cascader",
                    suffix=html.Span("PATH"),
                    multiple=True,
                    checkStrictly=True,
                    options=[{"label": "Parent", "value": "p", "children": [{"label": "Child", "value": "c"}]}],
                ),
                dac.TreeSelect(id="suffix-tree", suffix=html.Span("TREE")),
                dac.DatePicker(id="suffix-date", suffix=html.Span("DATE")),
                dac.TimePicker(id="suffix-time", suffix=html.Span("TIME")),
                dac.Text("Working", id="shimmer", shimmer={"duration": (1, 2)}),
                dac.BorderBeam(html.Div("Beam", style={"height": 40}), id="beams", items=[{"color": "red"}, {"color": "blue"}]),
                dac.CheckboxGroup(id="checkbox-group", options=["One"], classNames={"itemLabel": "custom-checkbox-label"}),
                dac.RadioGroup(id="radio-group", options=["One"], classNames={"itemLabel": "custom-radio-label"}),
                dac.Divider(id="global-divider"),
                dac.Table(
                    id="expand-table",
                    columns=[{"title": "Name", "dataIndex": "name"}],
                    dataSource=[{"key": "a", "name": "Alpha"}, {"key": "b", "name": "Beta"}],
                    expandable={"showExpandAll": True, "expandedRowRender": {"function": "upgrade.expanded"}},
                    pagination=False,
                    expandedAll=False,
                ),
                html.Pre(id="expand-state"),
                dac.Tabs(
                    id="overflow-tabs",
                    items=[{"key": str(i), "label": f"Tab {i}", "children": str(i)} for i in range(12)],
                    more={"trigger": "click"},
                    style={"width": 220},
                ),
                html.Pre(id="more-state"),
                dac.Listy(
                    id="wide-list",
                    rowKey={"function": "upgrade.key"},
                    height=70,
                    virtual=True,
                    scrollWidth=600,
                    rowHoverable=False,
                    style={"width": 200},
                    items=[{"children": "Wide list item"}],
                ),
            ],
            style={"padding": 20},
        ),
        inputNumber={"allowClear": {"label": "Clear amount", "clearIcon": html.Span("CLEAR")}},
        divider={"variant": "dotted"},
    )
    app.clientside_callback(
        "function(value, count) { return JSON.stringify([value, count]); }",
        Output("clear-state", "children"),
        Input("clear-number", "value"),
        Input("clear-number", "n_clear"),
    )
    app.clientside_callback(
        "function(keys, all) { return JSON.stringify([keys, all]); }",
        Output("expand-state", "children"),
        Input("expand-table", "expandedRowKeys"),
        Input("expand-table", "expandedAll"),
    )
    app.clientside_callback(
        "function(more) { return JSON.stringify(more); }",
        Output("more-state", "children"),
        Input("overflow-tabs", "more"),
    )
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 30)
    clear = wait.until(lambda driver: driver.find_element(By.CSS_SELECTOR, '[aria-label="Clear amount"]'))
    assert clear.get_attribute("tabindex") == "-1"
    assert "CLEAR" in clear.get_attribute("textContent")
    dash_duo.driver.execute_script("arguments[0].click()", clear)
    wait.until(lambda _: json.loads(dash_duo.find_element("#clear-state").text) == [None, 1])
    for text in ["AUTO", "PATH", "TREE", "DATE", "TIME"]:
        wait.until(lambda driver, text=text: text in driver.find_element(By.TAG_NAME, "body").text)
    wait.until(lambda driver: "Closed" in driver.find_element(By.TAG_NAME, "body").text)
    dash_duo.find_element("#suffix-select").click()
    wait.until(lambda driver: "Opened" in driver.find_element(By.TAG_NAME, "body").text)
    dash_duo.find_element("#shimmer").click()
    assert "shimmer" in dash_duo.find_element("#shimmer").get_attribute("class")
    assert dash_duo.find_element(".custom-checkbox-label")
    assert dash_duo.find_element(".custom-radio-label")
    assert "ant-divider-dotted" in dash_duo.find_element("#global-divider").get_attribute("class")
    expand = dash_duo.find_element("#expand-table thead button")
    expand.click()
    wait.until(lambda _: json.loads(dash_duo.find_element("#expand-state").text) == [["a", "b"], True])
    expand.click()
    wait.until(lambda _: json.loads(dash_duo.find_element("#expand-state").text) == [[], False])
    dash_duo.find_element("#overflow-tabs .ant-tabs-nav-more").click()
    wait.until(lambda _: json.loads(dash_duo.find_element("#more-state").text).get("open") is True)
    dash_duo.driver.execute_script("dash_clientside.set_props('overflow-tabs', {more: {open: false, trigger: 'click'}})")
    wait.until(lambda _: json.loads(dash_duo.find_element("#more-state").text).get("open") is False)
    assert dash_duo.get_logs() == []


def test_antd_670_picker_factories_and_pagination(dash_duo, tmp_path):
    (tmp_path / "callbacks.js").write_text(
        """window.dashAntdFunctions = {upgrade: {
            footer: function (props) {
                return React.createElement('button', {
                    type: 'button', className: props.className + ' custom-footer',
                    disabled: props.disabled, onClick: props.onClick
                }, props.children);
            }
        }};""",
        encoding="utf-8",
    )
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.TimePicker(
                    id="custom-time",
                    value="12:00:00",
                    components={"nowButton": {"function": "upgrade.footer"}, "okButton": {"function": "upgrade.footer"}},
                ),
                dac.Pagination(id="pagination", total=100, current=3, pageSize=10, showSizeChanger=True),
                html.Pre(id="pagination-state"),
            ],
            style={"padding": 20},
        ),
        locale="en-us",
    )
    app.clientside_callback(
        "function(current, size, recommended) { return JSON.stringify([current, size, recommended]); }",
        Output("pagination-state", "children"),
        Input("pagination", "current"),
        Input("pagination", "pageSize"),
        Input("pagination", "recommendPage"),
    )
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 30)
    dash_duo.wait_for_element("#custom-time", timeout=30).click()
    now = dash_duo.wait_for_element("button.ant-picker-now.custom-footer")
    wait.until(lambda _: now.is_displayed() and now.text == "Now")
    dash_duo.wait_for_element("button.ant-picker-ok.custom-footer").click()
    dash_duo.find_element(".ant-pagination .ant-select").click()
    option = wait.until(
        lambda driver: next(
            (
                item
                for item in driver.find_elements(By.CSS_SELECTOR, ".ant-select-item-option")
                if item.get_attribute("title") == "20 / page"
            ),
            None,
        )
    )
    assert isinstance(option, WebElement)
    option.click()
    wait.until(lambda _: json.loads(dash_duo.find_element("#pagination-state").text) == [3, 20, 2])
    assert dash_duo.get_logs() == []
