import json
from pathlib import Path
from typing import Any, cast

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_display.table import register_callbacks as register_table_callbacks
from src.callbacks.data_entry.upload import register_callbacks as register_upload_callbacks
from src.callbacks.extensions.dnd_kit import register_callbacks as register_dnd_callbacks
from src.callbacks.extensions.dnd_kit import show_typed_drop
from src.callbacks.navigation.tabs import register_callbacks as register_tabs_callbacks
from src.layouts.data_display.table.layout import drag_handle_rows, drag_sort_columns, drag_sort_rows
from src.layouts.extensions.dnd_kit.layout import drag_overlay, horizontal_drag, typed_drop

import dash_antd_components as dac

from .component_helpers import component_props

DOCS_ASSETS_FOLDER = str(Path(__file__).parents[1] / "src" / "assets")


def test_dnd_configuration_is_json_serializable():
    provider = dac.DragDropProvider(publishState=False, eventTypes=["dragEnd"], boundarySelector=".demo-boundary")
    sortable = dac.Sortable(sortableId=0, index=0, feedback="clone", dropAnimation={"duration": 80}, publishState=False)
    assert provider.to_plotly_json()["props"]["publishState"] is False
    assert provider.to_plotly_json()["props"]["boundarySelector"] == ".demo-boundary"
    props = sortable.to_plotly_json()["props"]
    assert props["sortableId"] == 0
    assert props["feedback"] == "clone"
    assert props["dropAnimation"] == {"duration": 80}


def test_custom_drag_overlay_demo_keeps_preview_distinct():
    provider = drag_overlay()
    source, overlay = component_props(component_props(component_props(provider)["children"])["children"])["children"]
    assert component_props(provider)["boundarySelector"] == ".dnd-kit-demo-boundary"
    assert "feedback" not in source.to_plotly_json()["props"]
    assert component_props(component_props(component_props(source)["children"])["children"][0])["children"] == "任务卡片"
    assert component_props(component_props(component_props(overlay)["children"])["children"][1])["children"] == "任务卡片预览"
    assert overlay.dropAnimation == {"duration": 180, "easing": "ease-out"}


def test_custom_drag_overlay_demo_shows_preview_while_dragging(dash_duo):
    app = Dash(__name__)
    app.layout = drag_overlay()
    dash_duo.start_server(app)
    source = dash_duo.wait_for_element("#dnd-overlay-source", timeout=30)
    source_position = source.location
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(36, 20).pause(0.2).perform()
    overlay = dash_duo.wait_for_element("#dnd-overlay-preview")
    WebDriverWait(dash_duo.driver, 5).until(lambda _: "任务卡片预览" in overlay.text)
    assert "拖动时显示简洁预览" in source.text
    assert source.location == source_position
    assert overlay.size["width"] > 0
    ActionChains(dash_duo.driver).move_by_offset(0, 300).pause(0.2).perform()
    boundary = dash_duo.driver.find_element(By.CSS_SELECTOR, ".dnd-kit-demo-boundary").rect
    preview = overlay.rect
    assert preview["y"] + preview["height"] <= boundary["y"] + boundary["height"] + 1
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.get_logs() == []


def test_typed_drop_demo_exposes_type_constraint_and_callback():
    provider = typed_drop()
    card, note, target = component_props(
        component_props(component_props(component_props(provider)["children"])["children"])["children"][0]
    )["children"]
    assert (card.type, note.type, target.accept) == ("card", "note", "card")
    app = Dash(__name__, suppress_callback_exceptions=True)
    register_dnd_callbacks(app)
    assert "dnd-typed-event.code" in app.callback_map
    assert component_props(horizontal_drag())["axis"] == "horizontal"


def test_typed_drop_demo_reports_only_accepted_target(dash_duo):
    app = Dash(__name__)
    app.layout = typed_drop()
    app.callback(
        Output("dnd-typed-event", "code"),
        Input("dnd-typed-provider", "dragEvent"),
        prevent_initial_call=True,
    )(show_typed_drop)
    dash_duo.start_server(app)
    target = dash_duo.wait_for_element('[data-dnd-droppable="typed-target"]', timeout=30)
    assert dash_duo.get_logs() == []
    for drag_id, expected_target in (("typed-card", "typed-target"), ("typed-note", None)):
        source = dash_duo.wait_for_element(f'[data-dnd-draggable="{drag_id}"]')
        (
            ActionChains(dash_duo.driver)
            .move_to_element(source)
            .click_and_hold()
            .move_by_offset(4, 0)
            .pause(0.2)
            .move_to_element(target)
            .pause(0.3)
            .release()
            .perform()
        )
        WebDriverWait(dash_duo.driver, 5).until(
            lambda _, expected=drag_id: (
                json.loads(dash_duo.driver.find_element(By.ID, "dnd-typed-event").text).get("source") == expected
            )
        )
        result = json.loads(dash_duo.driver.find_element(By.ID, "dnd-typed-event").text)
        assert result["target"] == expected_target
    assert dash_duo.get_logs() == []


def test_horizontal_drag_demo_stays_on_axis(dash_duo):
    app = Dash(__name__)
    app.layout = horizontal_drag()
    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('[data-dnd-draggable="horizontal-item"]', timeout=30)
    start = source.location
    (
        ActionChains(dash_duo.driver)
        .move_to_element(source)
        .click_and_hold()
        .move_by_offset(5, 0)
        .pause(0.2)
        .move_by_offset(50, 35)
        .pause(0.3)
        .perform()
    )
    moved = source.location
    assert moved["x"] > start["x"] + 20
    assert abs(moved["y"] - start["y"]) < 2
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.get_logs() == []


def test_horizontal_drag_demo_stays_inside_its_container(dash_duo):
    app = Dash(__name__)
    app.layout = horizontal_drag()
    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('[data-dnd-draggable="horizontal-item"]', timeout=30)
    boundary = dash_duo.driver.find_element(By.CSS_SELECTOR, ".dnd-kit-demo-boundary")
    initial = source.rect
    boundary_rect = boundary.rect

    (
        ActionChains(dash_duo.driver)
        .move_to_element(source)
        .click_and_hold()
        .move_by_offset(5, 0)
        .pause(0.2)
        .move_by_offset(500, 30)
        .pause(0.3)
        .perform()
    )
    moved = source.rect
    assert moved["x"] + moved["width"] <= boundary_rect["x"] + boundary_rect["width"] + 1
    assert abs(moved["y"] - initial["y"]) < 2
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("mode", ["default", "dark"])
def test_column_adapter_preserves_selection_cells(dash_duo, mode):
    provider = drag_sort_columns()
    component_props(provider)["children"].rowSelection = {"selectedRowKeys": []}
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = dac.ConfigProvider(provider, theme={"algorithm": mode})
    register_table_callbacks(app)
    dash_duo.start_server(app)
    dash_duo.wait_for_element('#table-drag-columns [data-dnd-sortable="name"]', timeout=30)
    assert (
        len(dash_duo.driver.find_elements(By.CSS_SELECTOR, "#table-drag-columns input[type=checkbox]"))
        == len(component_props(component_props(provider)["children"])["dataSource"]) + 1
    )
    assert len(dash_duo.driver.find_elements(By.CSS_SELECTOR, "#table-drag-columns th[data-dnd-sortable]")) == 5
    assert "胡彦斌" in dash_duo.driver.find_element(By.CSS_SELECTOR, "#table-drag-columns tbody").text
    assert dash_duo.driver.execute_script(
        "return [...document.querySelectorAll('[data-dnd-overlay]')].every(node => node.getBoundingClientRect().height === 0)"
    )
    assert dash_duo.get_logs() == []


def test_table_drag_examples_select_their_dom_targets():
    rows = component_props(component_props(drag_sort_rows())["children"])["dataSource"]
    columns = component_props(component_props(drag_sort_columns())["children"])["columns"]
    handle_rows = component_props(component_props(drag_handle_rows())["children"])["dataSource"]

    assert all(row["name"].elementSelector == "tr" for row in rows)
    assert all(column["title"].elementSelector == "th" for column in columns)
    assert all(row["sort"].elementSelector == "tr" for row in handle_rows)
    assert all(row["sort"].tag == "button" for row in handle_rows)


def test_table_drag_examples_use_axis_constraints_and_clientside_callbacks():
    row_provider = drag_sort_rows()
    column_provider = drag_sort_columns()
    handle_provider = drag_handle_rows()
    providers = (row_provider, column_provider, handle_provider)
    assert [
        (component_props(provider)["axis"], component_props(provider)["pointerActivationDistance"]) for provider in providers
    ] == [
        ("vertical", 1),
        ("horizontal", 1),
        ("vertical", 1),
    ]
    assert all(getattr(provider, "eventTypes", ["dragEnd"]) == ["dragEnd"] for provider in providers)

    app = Dash(__name__, suppress_callback_exceptions=True)
    register_table_callbacks(app)
    for target in ("table-drag-rows.dataSource", "table-drag-handle.dataSource"):
        assert target in app.callback_map
        registration = next(item for item in app._callback_list if item["output"] == target)
        assert registration["clientside_function"]["namespace"] == "docs"
    assert "table-drag-columns.columns" not in app.callback_map


@pytest.mark.parametrize(
    ("layout", "source_selector", "target_selector", "item_selector", "expected_first"),
    [
        (drag_sort_rows, '[data-dnd-sortable="1"]', '[data-dnd-sortable="3"]', "#table-drag-rows tbody tr", "2"),
        (
            drag_sort_columns,
            '[data-dnd-sortable="name"]',
            '[data-dnd-sortable="age"]',
            "#table-drag-columns thead th",
            "性别",
        ),
        (drag_handle_rows, '[data-dnd-handle="1"]', '[data-dnd-handle="3"]', "#table-drag-handle tbody tr", "2"),
    ],
)
def test_table_drag_examples_reorder_without_server_callbacks(
    dash_duo, layout, source_selector, target_selector, item_selector, expected_first
):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = layout()
    register_table_callbacks(app)

    dash_duo.start_server(app)
    source = dash_duo.wait_for_element(source_selector, timeout=30)
    target = dash_duo.wait_for_element(target_selector, timeout=30)
    row_geometry = """
        return [...document.querySelectorAll(arguments[0])]
            .filter(row => !row.hasAttribute('data-dnd-placeholder'))
            .map(row => ({key: row.dataset.rowKey, height: row.getBoundingClientRect().height,
                widths: [...row.cells].map(cell => cell.getBoundingClientRect().width)}));
    """
    initial_rows = dash_duo.driver.execute_script(row_geometry, item_selector) if layout is not drag_sort_columns else []
    dash_duo.driver.execute_script(
        """
        const selector = arguments[0], expected = arguments[1];
        const fetch = window.fetch;
        window.dragMetrics = {requests: 0, frames: 0};
        window.fetch = function(input, ...args) {
            if (String(input).includes('_dash-update-component')) window.dragMetrics.requests++;
            return fetch.call(this, input, ...args);
        };
        window.addEventListener('pointerup', () => {
            const started = performance.now();
            const sample = () => {
                window.dragMetrics.frames++;
                const first = document.querySelector(selector);
                if (first && (first.dataset.rowKey || first.innerText) === expected) {
                    window.dragMetrics.dropMs = performance.now() - started;
                } else if (performance.now() - started < 2000) requestAnimationFrame(sample);
            };
            requestAnimationFrame(sample);
        }, {once: true, capture: true});
        """,
        item_selector,
        expected_first,
    )
    actions = ActionChains(dash_duo.driver).move_to_element(source).click_and_hold()
    if layout is drag_sort_columns:
        actions.move_by_offset(3, 0).pause(0.2).move_to_element(target)
    else:
        actions.move_by_offset(0, 35).pause(0.2).move_by_offset(0, 70)
    actions.pause(0.2).release().perform()

    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: (
            driver.find_elements(By.CSS_SELECTOR, item_selector)
            and (
                driver.find_elements(By.CSS_SELECTOR, item_selector)[0].get_attribute("data-row-key")
                or driver.find_elements(By.CSS_SELECTOR, item_selector)[0].text
            )
            == expected_first
        )
    )
    if layout is drag_sort_columns:
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:nth-child(3)").text == "姓名"
        )
        source = WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: next(
                (
                    element
                    for element in driver.find_elements(By.CSS_SELECTOR, source_selector)
                    if element.rect["width"] > 0 and not element.get_attribute("data-dnd-state") == "dragging"
                ),
                None,
            )
        )
        assert isinstance(source, WebElement)
        (
            ActionChains(dash_duo.driver)
            .move_to_element(source)
            .click_and_hold()
            .move_by_offset(-3, 0)
            .pause(0.2)
            .move_to_element(dash_duo.driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:first-child"))
            .pause(0.2)
            .release()
            .perform()
        )
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: (
                driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:first-child").text == "姓名"
                and driver.find_element(By.CSS_SELECTOR, "#table-drag-columns tbody tr:first-child td:first-child").text
                == "胡彦斌"
            )
        )
    else:
        final_rows = dash_duo.driver.execute_script(row_geometry, item_selector)
        initial_by_key = {row["key"]: row for row in initial_rows}
        assert len(final_rows) == len(initial_rows)
        for row in final_rows:
            assert row["height"] == pytest.approx(initial_by_key[row["key"]]["height"], abs=1)
            assert row["widths"] == pytest.approx(initial_by_key[row["key"]]["widths"], abs=1)
    metrics = dash_duo.driver.execute_script("return window.dragMetrics")
    assert metrics["requests"] == 0
    assert metrics["dropMs"] < 150
    print(f"{layout.__name__}: {metrics}")
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize(
    ("layout", "source_selector", "target_selector", "moving_selector", "follower_selector", "axis"),
    [
        (
            drag_sort_columns,
            '[data-dnd-sortable="name"]',
            '[data-dnd-sortable="age"]',
            "#table-drag-columns thead th:first-child",
            "#table-drag-columns tbody tr:first-child td:first-child",
            "x",
        ),
        (
            drag_handle_rows,
            '[data-dnd-handle="1"]',
            '[data-dnd-handle="3"]',
            '#table-drag-handle tbody tr[data-row-key="1"]',
            '#table-drag-handle tbody tr[data-row-key="1"] td:nth-child(2)',
            "y",
        ),
    ],
)
def test_table_drag_preview_moves_body_before_release(
    dash_duo, layout, source_selector, target_selector, moving_selector, follower_selector, axis
):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = layout()
    register_table_callbacks(app)

    dash_duo.start_server(app)
    source = dash_duo.wait_for_element(source_selector, timeout=30)
    dash_duo.wait_for_element(target_selector, timeout=30)
    moving = dash_duo.driver.find_element(By.CSS_SELECTOR, moving_selector)
    follower = dash_duo.driver.find_element(By.CSS_SELECTOR, follower_selector)
    initial_moving = moving.rect[axis]
    initial_follower = follower.rect[axis]
    initial_height = moving.rect["height"]
    initial_widths = dash_duo.driver.execute_script(
        "return [...arguments[0].cells || []].map(cell => cell.getBoundingClientRect().width)", moving
    )

    if axis == "x":
        (
            ActionChains(dash_duo.driver)
            .move_to_element(source)
            .click_and_hold()
            .move_by_offset(70, 0)
            .pause(0.3)
            .move_by_offset(60, 0)
            .pause(0.3)
            .perform()
        )
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: (
                driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:first-child").text == "姓名"
                and driver.find_element(By.CSS_SELECTOR, "#table-drag-columns tbody tr:first-child td:first-child").text
                == "胡彦斌"
            )
        )
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: driver.execute_script(
                "return [...document.querySelectorAll('#table-drag-columns tbody td:first-child')]"
                ".every(cell => getComputedStyle(cell).opacity === '0.5')"
            )
        )
        assert dash_duo.driver.find_elements(By.CSS_SELECTOR, "[data-dnd-overlay][data-dnd-dragging]")
        assert dash_duo.driver.execute_script(
            "return document.querySelector('[data-dnd-overlay][data-dnd-dragging]').getBoundingClientRect().height > 0"
        )
    else:
        (
            ActionChains(dash_duo.driver)
            .move_to_element(source)
            .click_and_hold()
            .move_by_offset(0, 35)
            .pause(0.2)
            .move_by_offset(0, 35)
            .pause(0.2)
            .perform()
        )
        WebDriverWait(dash_duo.driver, 10).until(lambda _: abs(moving.rect[axis] - initial_moving) > 1)
        assert moving.rect[axis] - initial_moving == pytest.approx(70, abs=3)
        assert moving.rect["height"] == pytest.approx(initial_height, abs=1)
        assert dash_duo.driver.execute_script(
            "return [...arguments[0].cells].map(cell => cell.getBoundingClientRect().width)", moving
        ) == pytest.approx(initial_widths, abs=1)
        WebDriverWait(dash_duo.driver, 10).until(
            lambda _: abs((follower.rect[axis] - initial_follower) - (moving.rect[axis] - initial_moving)) < 2
        )
    ActionChains(dash_duo.driver).release().perform()
    if axis == "x":
        WebDriverWait(dash_duo.driver, 10).until(
            lambda driver: not driver.find_elements(By.CSS_SELECTOR, "[data-dnd-overlay][data-dnd-dragging]")
        )
        assert dash_duo.driver.execute_script(
            "return [...document.querySelectorAll('[data-dnd-overlay]')].every(node => node.getBoundingClientRect().height === 0)"
        )
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize("layout", [drag_sort_rows, drag_handle_rows])
def test_table_drag_keeps_multiline_rows_stable(dash_duo, layout):
    provider = layout()
    component_props(provider)["children"].dataSource[0]["address"] = "Long text " * 40
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = html.Div(provider, style={"width": 600, "maxWidth": "100%"})
    register_table_callbacks(app)
    dash_duo.start_server(app)

    table_id = component_props(provider)["children"].id
    row = dash_duo.wait_for_element(f'#{table_id} tr[data-row-key="1"]', timeout=30)
    selector = '[data-dnd-handle="1"]' if layout is drag_handle_rows else '[data-dnd-sortable="1"]'
    handle = row.find_element(By.CSS_SELECTOR, selector)
    height = row.rect["height"]
    widths = dash_duo.driver.execute_script("return [...arguments[0].cells].map(cell => cell.getBoundingClientRect().width)", row)
    assert height > 80
    ActionChains(dash_duo.driver).move_to_element(handle).click_and_hold().move_by_offset(0, 30).pause(0.2).perform()
    assert row.rect["height"] == pytest.approx(height, abs=1)
    assert dash_duo.driver.execute_script(
        "return [...arguments[0].cells].map(cell => cell.getBoundingClientRect().width)", row
    ) == pytest.approx(widths, abs=1)
    ActionChains(dash_duo.driver).release().perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: not driver.find_elements(By.CSS_SELECTOR, f"#{table_id} [data-dnd-dragging]")
    )
    assert row.rect["height"] == pytest.approx(height, abs=1)
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, f"#{table_id} [data-dnd-placeholder]")
    assert dash_duo.get_logs() == []


def test_table_handle_does_not_activate_from_other_cells(dash_duo):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = drag_handle_rows()
    register_table_callbacks(app)
    dash_duo.start_server(app)
    handle = dash_duo.wait_for_element('#table-drag-handle [data-dnd-handle="1"]', timeout=30)
    assert handle.tag_name == "button"
    assert dash_duo.driver.execute_script("return arguments[0].parentElement.tagName", handle) == "TD"
    name = dash_duo.driver.find_element(By.CSS_SELECTOR, '#table-drag-handle tr[data-row-key="1"] td:nth-child(2)')
    ActionChains(dash_duo.driver).move_to_element(name).click_and_hold().move_by_offset(0, 70).pause(0.2).perform()
    assert not dash_duo.driver.find_elements(By.CSS_SELECTOR, "#table-drag-handle [data-dnd-dragging]")
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.driver.find_element(By.CSS_SELECTOR, "#table-drag-handle tbody tr").get_attribute("data-row-key") == "1"
    assert dash_duo.get_logs() == []


def test_table_row_feedback_works_without_docs_styles(dash_duo):
    provider = drag_handle_rows()
    component_props(provider)["children"].className = "standalone-table"
    for row in component_props(component_props(provider)["children"])["dataSource"]:
        row["sort"].elementSelector = ".ant-table-row"
    app = Dash(__name__)
    app.layout = html.Div(provider, style={"width": 600})
    dash_duo.start_server(app)
    handle = dash_duo.wait_for_element('[data-dnd-handle="1"]')
    row = dash_duo.driver.find_element(By.CSS_SELECTOR, 'tr[data-row-key="1"]')
    height = row.rect["height"]
    widths = dash_duo.driver.execute_script("return [...arguments[0].cells].map(cell => cell.getBoundingClientRect().width)", row)
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(0, 30).pause(0.2).perform()
    assert row.rect["height"] == pytest.approx(height, abs=1)
    assert dash_duo.driver.execute_script(
        "return [...arguments[0].cells].map(cell => cell.getBoundingClientRect().width)", row
    ) == pytest.approx(widths, abs=1)
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.get_logs() == []


def test_tabs_drag_event_updates_items_and_tab_bar_keys():
    app = Dash(__name__, suppress_callback_exceptions=True)
    register_tabs_callbacks(app)
    callback = next(entry for entry in app._callback_list if "tabs-draggable-demo.items" in entry["output"])
    assert callback["clientside_function"] == {"namespace": "docs", "function_name": "reorderTabs"}
    assert callback["inputs"] == [{"id": "tabs-draggable-provider", "property": "dragEvent"}]
    assert callback["state"] == [{"id": "tabs-draggable-demo", "property": "items"}]


def test_upload_drag_event_updates_file_order():
    app = Dash(__name__, suppress_callback_exceptions=True)
    register_upload_callbacks(app)
    callback = next(entry for entry in app._callback_list if entry["output"] == "upload-sortable-target.fileList")
    assert callback["clientside_function"] == {"namespace": "docs", "function_name": "reorderUploadFiles"}
    assert callback["inputs"] == [{"id": "upload-sortable-provider", "property": "dragEvent"}]
    assert callback["state"] == [{"id": "upload-sortable-target", "property": "fileList"}]


def test_provider_state_is_available_when_drag_events_are_disabled(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DragDropProvider(
                [
                    dac.Draggable("Drag", dragId="source", id="dnd-state-source"),
                    dac.Droppable("Drop", dropId="target", id="dnd-state-target"),
                ],
                id="dnd-state-provider",
                eventTypes=[],
                pointerActivationDistance=1,
            ),
            html.Div(id="dnd-state-output"),
        ]
    )

    @app.callback(
        Output("dnd-state-output", "children"),
        Input("dnd-state-provider", "status"),
        Input("dnd-state-provider", "activeId"),
        Input("dnd-state-provider", "overId"),
    )
    def show_state(status, active_id, over_id):
        return f"{status}:{active_id}:{over_id}"

    dash_duo.start_server(app)
    source = dash_duo.wait_for_element("#dnd-state-source")
    target = dash_duo.wait_for_element("#dnd-state-target")
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(20, 0).perform()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.ID, "dnd-state-output").text.startswith("dragging:source:")
    )
    ActionChains(dash_duo.driver).move_to_element(target).release().perform()
    dash_duo.wait_for_text_to_equal("#dnd-state-output", "idle:None:None", timeout=10)
    assert dash_duo.get_logs() == []


def test_sortable_button_with_handle_has_no_nested_button(dash_duo):
    app = Dash(__name__)
    app.layout = dac.DragDropProvider(
        dac.Sortable(
            "Item",
            sortableId="item",
            index=0,
            tag="button",
            handle="Move",
            handleAriaLabel="Move item",
        )
    )

    dash_duo.start_server(app)
    button = dash_duo.wait_for_element('button[data-dnd-sortable="item"]')
    assert button.get_attribute("data-dnd-handle") == "item"
    assert button.get_attribute("aria-label") == "Move item"
    assert button.find_elements(By.TAG_NAME, "button") == []
    assert dash_duo.get_logs() == []


def test_state_publication_can_be_disabled_without_disabling_drag_events(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DragDropProvider(
                dac.Sortable("Move", id="quiet-item", sortableId=0, index=0, publishState=False, isDragging=False),
                id="quiet-provider",
                publishState=False,
                status="idle",
                pointerActivationDistance=1,
            ),
            html.Div(id="quiet-output"),
        ]
    )

    @app.callback(
        Output("quiet-output", "children"),
        Input("quiet-provider", "dragEvent"),
        Input("quiet-provider", "status"),
        Input("quiet-item", "isDragging"),
    )
    def show(event, status, dragging):
        return f"{event['type'] if event else 'none'}:{status}:{dragging}"

    dash_duo.start_server(app)
    item = dash_duo.wait_for_element("#quiet-item")
    dash_duo.wait_for_text_to_equal("#quiet-output", "none:idle:False")
    ActionChains(dash_duo.driver).click_and_hold(item).move_by_offset(25, 0).pause(0.2).perform()
    assert item.get_attribute("data-dnd-state") == "dragging"
    assert dash_duo.driver.find_element(By.ID, "quiet-output").text == "none:idle:False"
    ActionChains(dash_duo.driver).release().perform()
    dash_duo.wait_for_text_to_equal("#quiet-output", "dragEnd:idle:False")
    assert dash_duo.get_logs() == []


def test_throttled_drag_move_publishes_serialized_event(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DragDropProvider(
                dac.Draggable("Move", dragId="move-item", publishState=False),
                id="move-provider",
                eventTypes=["dragMove"],
                publishState=False,
                dragMoveThrottle=50,
                pointerActivationDistance=1,
            ),
            html.Div(id="move-output"),
        ]
    )

    @app.callback(Output("move-output", "children"), Input("move-provider", "dragEvent"))
    def show(event):
        if not event:
            return "waiting"
        return f"{event['type']}:{event['source']['id']}:{bool(event['position'])}"

    dash_duo.start_server(app)
    item = dash_duo.wait_for_element('[data-dnd-draggable="move-item"]')
    (
        ActionChains(dash_duo.driver)
        .click_and_hold(item)
        .move_by_offset(20, 0)
        .pause(0.15)
        .move_by_offset(20, 0)
        .pause(0.15)
        .perform()
    )
    dash_duo.wait_for_text_to_equal("#move-output", "dragMove:move-item:True")
    ActionChains(dash_duo.driver).release().perform()
    assert dash_duo.get_logs() == []


def test_drag_overlay_preserves_standard_root_attributes(dash_duo):
    app = Dash(__name__)
    app.layout = dac.DragDropProvider(
        [
            dac.Sortable("Item", sortableId="item", index=0),
            dac.DragOverlay(
                "Preview",
                id="overlay-root",
                tag="span",
                role="status",
                tabIndex=-1,
                lang="en",
                **cast(dict[str, Any], {"aria-label": "Drag preview", "data-probe": "overlay"}),
            ),
        ]
    )
    dash_duo.start_server(app)
    overlay = dash_duo.wait_for_element("#overlay-root")
    assert overlay.tag_name == "span"
    assert overlay.get_attribute("role") == "status"
    assert overlay.get_attribute("aria-label") == "Drag preview"
    assert overlay.get_attribute("data-probe") == "overlay"
    assert overlay.get_attribute("tabindex") == "-1"
    assert overlay.get_attribute("data-dnd-overlay") == "true"
    assert dash_duo.get_logs() == []


def test_sortable_as_child_preserves_native_child_ref(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        [
            dac.DragDropProvider(
                html.Div(
                    dac.Table(
                        columns=[{"dataIndex": "name", "render": {"function": "tests.refChild"}}],
                        dataSource=[{"key": "1", "name": "Child"}],
                        pagination=False,
                    ),
                    id="ref-host",
                )
            ),
            dac.Button("Clear", id="clear-ref"),
        ]
    )
    app.index_string = app.index_string.replace(
        "{%renderer%}",
        """<script>
        window.refCalls = [];
        window.dashAntdFunctions = {tests: {refChild: function () {
            const ref = node => { window.refCalls.push(node ? 'attached' : 'detached'); };
            const child = React.createElement('button', {ref}, 'Child');
            return React.createElement(window.dash_antd_components.Sortable,
                {sortableId: 'ref', index: 0, asChild: true, setProps: () => {}}, child);
        }}};
    </script>{%renderer%}""",
    )

    @app.callback(Output("ref-host", "children"), Input("clear-ref", "n_clicks"), prevent_initial_call=True)
    def clear(_clicks):
        return []

    dash_duo.start_server(app)
    dash_duo.wait_for_element('[data-dnd-sortable="ref"]')
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: driver.execute_script("return window.refCalls.includes('attached')"))
    dash_duo.find_element("#clear-ref").click()
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: driver.execute_script("return window.refCalls.at(-1) === 'detached'"))
    assert dash_duo.driver.execute_script("return window.refCalls.at(-1)") == "detached"
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize(
    "finish_key, title, value",
    [
        (Keys.ESCAPE, "姓名", "胡彦斌"),
        (Keys.SPACE, "性别", "男"),
    ],
)
def test_column_keyboard_commit_or_cancel(dash_duo, finish_key, title, value):
    app = Dash(__name__, assets_folder=DOCS_ASSETS_FOLDER, suppress_callback_exceptions=True)
    app.layout = drag_sort_columns()
    register_table_callbacks(app)
    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('#table-drag-columns [data-dnd-sortable="name"]', timeout=30)
    source.send_keys(Keys.SPACE)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_elements(By.CSS_SELECTOR, "[data-dnd-overlay][data-dnd-dragging]")
    )
    source.send_keys(Keys.ARROW_RIGHT)
    source.send_keys(finish_key)
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: not driver.find_elements(By.CSS_SELECTOR, "[data-dnd-overlay][data-dnd-dragging]")
    )
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element(By.CSS_SELECTOR, "#table-drag-columns thead th:first-child").text == title
    )
    assert dash_duo.driver.find_element(By.CSS_SELECTOR, "#table-drag-columns tbody tr:first-child td:first-child").text == value
    assert dash_duo.get_logs() == []
