"""Ant Design 6.7.1 sorting regressions across the Dash boundary."""

from dash import Dash, html
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_table_refreshes_sorter_after_columns_change(dash_duo, tmp_path):
    (tmp_path / "sorters.js").write_text(
        """window.dashAntdFunctions = {upgrade671: {
            ascending: (a, b) => a.value - b.value,
            descending: (a, b) => b.value - a.value
        }};""",
        encoding="utf-8",
    )
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = dac.ConfigProvider(
        html.Div(
            dac.Table(
                id="changing-sorter",
                columns=[
                    {
                        "title": "Value",
                        "dataIndex": "value",
                        "key": "value",
                        "sorter": {"function": "upgrade671.ascending"},
                        "sortOrder": "ascend",
                    }
                ],
                dataSource=[{"key": str(value), "value": value} for value in (3, 1, 2)],
                pagination=False,
            )
        )
    )
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 20)

    def displayed_values():
        return [row.text for row in dash_duo.find_elements("#changing-sorter tbody tr.ant-table-row td")]

    wait.until(lambda _: displayed_values() == ["1", "2", "3"])
    dash_duo.driver.execute_script("""
        dash_clientside.set_props('changing-sorter', {columns: [{
            title: 'Value', dataIndex: 'value', key: 'value',
            sorter: {function: 'upgrade671.descending'}, sortOrder: 'ascend'
        }]});
    """)
    wait.until(lambda _: displayed_values() == ["3", "2", "1"])
    assert dash_duo.get_logs() == []
