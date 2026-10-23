import threading
from pathlib import Path

from dash import ClientsideFunction, Dash, Input, Output, State, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.data_display.listy.layout import drag_sorting
from src.layouts.data_display.table.layout import DATA, drag_sort_columns
from src.layouts.extensions.dnd_kit.layout import sortable

from .component_helpers import component_props

ASSETS = str(Path(__file__).parents[1] / "src/assets")


def test_sortable_example_has_no_post_drop_animation():
    demo = sortable()
    assert component_props(demo)["publishState"] is False
    sortable_list = next(
        child
        for child in component_props(component_props(component_props(demo)["children"])["children"])["children"]
        if getattr(child, "id", None) == "dnd-sortable-list"
    )
    output = component_props(component_props(component_props(demo)["children"])["children"])["children"][-1]
    assert [item["key"] for item in output.items] == ["callback-output"]
    for index, item in enumerate(component_props(sortable_list)["children"]):
        props = item.to_plotly_json()["props"]
        assert props["index"] == index
        assert props["publishState"] is False
        assert props["dropAnimation"] is None
        assert props["transition"]["idle"] is False


def test_listy_sortable_example_keeps_drag_state_local():
    demo = drag_sorting()
    assert component_props(demo)["publishState"] is False
    for index, item in enumerate(component_props(component_props(demo)["children"])["items"]):
        props = item["children"].to_plotly_json()["props"]
        assert props["index"] == index
        assert props["publishState"] is False
        assert props["dropAnimation"] is None
        assert props["transition"]["idle"] is False


def test_sortable_commits_while_server_save_is_blocked(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS, suppress_callback_exceptions=True)
    app.layout = sortable()
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="reorderSortableChildren"),
        Output("dnd-sortable-list", "children"),
        Output("dnd-sortable-event", "code"),
        Output("dnd-sortable-order", "data"),
        Input("dnd-sortable-provider", "dragEvent"),
        State("dnd-sortable-list", "children"),
        State("dnd-sortable-order", "data"),
        prevent_initial_call=True,
    )
    save_started = threading.Event()
    finish_save = threading.Event()
    orders = []

    @app.callback(Output("dnd-sortable-save-response", "data"), Input("dnd-sortable-order", "data"), prevent_initial_call=True)
    def save(order):
        orders.append(order)
        save_started.set()
        finish_save.wait(10)
        return order

    dash_duo.start_server(app)
    dash_duo.wait_for_element('#dnd-sortable-list [data-dnd-handle="sortable-1"]', timeout=30)
    try:
        for source_id, target_id, expected_first in [(1, 3, "sortable-2"), (2, 5, "sortable-3")]:
            source = dash_duo.driver.find_element(By.CSS_SELECTOR, f'[data-dnd-handle="sortable-{source_id}"]')
            target = dash_duo.driver.find_element(
                By.CSS_SELECTOR, f'#dnd-sortable-list [data-dnd-sortable="sortable-{target_id}"]'
            )
            ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(0, 3).pause(0.1).move_to_element(target).pause(
                0.2
            ).release().perform()
            WebDriverWait(dash_duo.driver, 5).until(
                lambda driver, expected_first=expected_first: (
                    driver.find_element(By.CSS_SELECTOR, "#dnd-sortable-list li").get_attribute("data-dnd-sortable")
                    == expected_first
                )
            )
        assert save_started.wait(3)
        WebDriverWait(dash_duo.driver, 5).until(lambda _: len(orders) == 2)
        assert not finish_save.is_set()
        assert orders[-1]["revision"] == 2
        assert orders[-1]["ids"] == ["sortable-3", "sortable-1", "sortable-4", "sortable-5", "sortable-2"]
        assert set(orders[-1]) == {"ids", "revision"}
        # Escape must restore the current order and must not issue another save.
        source = dash_duo.driver.find_element(By.CSS_SELECTOR, '[data-dnd-handle="sortable-3"]')
        ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(0, 90).pause(0.2).send_keys(
            Keys.ESCAPE
        ).release().perform()
        assert (
            dash_duo.driver.find_element(By.CSS_SELECTOR, "#dnd-sortable-list li").get_attribute("data-dnd-sortable")
            == "sortable-3"
        )
        assert len(orders) == 2
    finally:
        finish_save.set()
    assert dash_duo.get_logs() == []


def test_columns_commit_without_sorting_callback_and_accept_external_reset(dash_duo):
    provider = drag_sort_columns()
    original = component_props(component_props(provider)["children"])["columns"]
    app = Dash(__name__, assets_folder=ASSETS)
    app.layout = html.Div([html.Button("Reset", id="reset"), provider, html.Pre(id="column-order")])

    app.clientside_callback(
        "columns => columns.map(column => column.key).join(',')",
        Output("column-order", "children"),
        Input("table-drag-columns", "columns"),
    )

    @app.callback(Output("table-drag-columns", "columns"), Input("reset", "n_clicks"), prevent_initial_call=True)
    def reset(_clicks):
        return original

    dash_duo.start_server(app)
    dash_duo.wait_for_element('#table-drag-columns [data-dnd-sortable="name"]', timeout=30)
    expected_keys = [row["key"] for row in DATA]
    assert [row["key"] for row in component_props(component_props(provider)["children"])["dataSource"]] == expected_keys
    for source_id, target_id, expected in [
        ("name", "age", "genderLabel,age,name,email,address"),
        ("genderLabel", "name", "age,name,genderLabel,email,address"),
    ]:
        source = dash_duo.driver.find_element(By.CSS_SELECTOR, f'#table-drag-columns [data-dnd-sortable="{source_id}"]')
        target = dash_duo.driver.find_element(By.CSS_SELECTOR, f'#table-drag-columns [data-dnd-sortable="{target_id}"]')
        ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(3, 0).pause(0.1).move_to_element(target).pause(
            0.2
        ).release().perform()
        dash_duo.wait_for_text_to_equal("#column-order", expected)
        assert [
            row.get_attribute("data-row-key")
            for row in dash_duo.driver.find_elements(By.CSS_SELECTOR, "#table-drag-columns tbody tr[data-row-key]")
        ] == expected_keys
    source = dash_duo.find_element('#table-drag-columns [data-dnd-sortable="age"]')
    target = dash_duo.find_element('#table-drag-columns [data-dnd-sortable="name"]')
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(3, 0).pause(0.1).move_to_element(target).pause(
        0.2
    ).perform()
    dash_duo.driver.execute_script("document.getElementById('reset').click()")
    dash_duo.wait_for_text_to_equal("#column-order", "name,genderLabel,age,email,address")
    assert dash_duo.find_element("#table-drag-columns thead th:first-child").text == "年龄"
    ActionChains(dash_duo.driver).release().perform()
    WebDriverWait(dash_duo.driver, 5).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:first-child").text == "姓名"
    )
    dash_duo.wait_for_text_to_equal("#column-order", "name,genderLabel,age,email,address")
    assert dash_duo.find_element("#table-drag-columns tbody tr:first-child td:first-child").text == "胡彦斌"
    assert dash_duo.get_logs() == []


def test_listy_reorders_and_cancels_without_server_requests(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS)
    app.layout = html.Div([drag_sorting(), html.Pre(id="list-order")])
    app.clientside_callback(
        ClientsideFunction(namespace="docs", function_name="reorderListyItems"),
        Output("listy-drag-sorting-list", "items"),
        Input("listy-drag-sorting-provider", "dragEvent"),
        State("listy-drag-sorting-list", "items"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        "items => items.map(item => item.id).join(',')",
        Output("list-order", "children"),
        Input("listy-drag-sorting-list", "items"),
    )
    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('[data-dnd-handle="0"]', timeout=30)
    target = dash_duo.find_element('[data-dnd-sortable="2"]')
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(0, 3).pause(0.1).move_to_element(target).pause(
        0.2
    ).release().perform()
    expected = ",".join(map(str, [1, 2, 0, *range(3, 20)]))
    dash_duo.wait_for_text_to_equal("#list-order", expected)
    source = dash_duo.find_element('[data-dnd-handle="1"]')
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(0, 90).pause(0.2).send_keys(
        Keys.ESCAPE
    ).release().perform()
    dash_duo.wait_for_text_to_equal("#list-order", expected)
    requests = dash_duo.driver.execute_script(
        "return performance.getEntriesByType('resource').filter(entry => entry.name.includes('_dash-update-component')).length"
    )
    assert requests == 0
    assert dash_duo.get_logs() == []
