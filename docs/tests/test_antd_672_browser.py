"""Ant Design 6.7.2 regressions across the Dash boundary."""

from dash import Dash, html
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_grouped_columns_keep_default_sort_order(dash_duo, tmp_path):
    (tmp_path / "sorter.js").write_text(
        "window.dashAntdFunctions = {upgrade672: {sort: (a, b) => a.value - b.value}};",
        encoding="utf-8",
    )
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = dac.Table(
        id="grouped-sort",
        columns=[
            {
                "title": "Group",
                "children": [
                    {
                        "title": "Value",
                        "dataIndex": "value",
                        "key": "value",
                        "sorter": {"function": "upgrade672.sort"},
                        "defaultSortOrder": "ascend",
                    }
                ],
            }
        ],
        dataSource=[{"key": str(value), "value": value} for value in (3, 1, 2)],
        pagination=False,
    )
    dash_duo.start_server(app)
    WebDriverWait(dash_duo.driver, 20).until(
        lambda _: [cell.text for cell in dash_duo.find_elements("#grouped-sort tbody tr.ant-table-row td")] == ["1", "2", "3"]
    )
    assert dash_duo.get_logs() == []


def test_layout_classes_checkbox_indeterminate_and_zero_field_name(dash_duo):
    app = Dash(__name__)
    app.layout = dac.ConfigProvider(
        html.Div(
            [
                dac.Layout(
                    [
                        dac.Header("Header", id="custom-header", prefixCls="custom-layout", rootClassName="header-root"),
                        dac.Content("Content", id="custom-content", prefixCls="custom-layout", rootClassName="content-root"),
                        dac.Footer("Footer", id="custom-footer", prefixCls="custom-layout", rootClassName="footer-root"),
                    ]
                ),
                dac.Checkbox("Partial", id="partial-checkbox", indeterminate=True),
                dac.Form(
                    [
                        dac.FormItem(dac.Input(), name=0, rules=[{"required": True}]),
                        dac.Button("Submit", id="submit-zero", htmlType="submit"),
                    ],
                    id="zero-form",
                ),
            ]
        ),
        locale="en-us",
    )
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 20)
    for section in ("header", "content", "footer"):
        element = dash_duo.wait_for_element(f"#custom-{section}")
        assert f"{section}-root" in element.get_attribute("class")
        assert f"custom-layout-{section}" in element.get_attribute("class")
        assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).boxSizing", element) == "border-box"
    assert dash_duo.driver.execute_script("return getComputedStyle(document.querySelector('#custom-header')).height") == "64px"
    checkbox = dash_duo.wait_for_element("#partial-checkbox")
    wait.until(lambda _: checkbox.get_property("indeterminate") is True)
    checkbox.click()
    wait.until(lambda _: checkbox.get_property("checked") is True and checkbox.get_property("indeterminate") is True)
    checkbox.send_keys(Keys.SPACE)
    wait.until(lambda _: checkbox.get_property("checked") is False and checkbox.get_property("indeterminate") is True)
    dash_duo.find_element("#submit-zero").click()
    wait.until(lambda _: dash_duo.find_elements("#zero-form .ant-form-item-explain-error"))
    message = wait.until(lambda _: dash_duo.find_element("#zero-form .ant-form-item-explain-error").text)
    assert "0" in message
    assert "undefined" not in message
    assert dash_duo.get_logs() == []
