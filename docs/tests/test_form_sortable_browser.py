"""Dynamically added form fields move with the pointer and commit once on drop."""

import json
from pathlib import Path

from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.data_entry.form_lists import register_sortable_callbacks
from src.layouts.app import configure_dash
from src.layouts.data_entry.form.lists import sortable_list

import dash_antd_components as dac


def test_added_form_rows_follow_pointer_and_commit_order(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    app.layout = dac.ConfigProvider([sortable_list(), html.Pre(id="sort-result")])
    register_sortable_callbacks(app)
    app.clientside_callback(
        "values => JSON.stringify(values)", Output("sort-result", "children"), Input("form-sortable-output", "data")
    )
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 15)
    dash_duo.wait_for_element("#form-sortable-add", timeout=30)
    for count in range(1, 4):
        dash_duo.find_element("#form-sortable-add").click()
        wait.until(
            lambda driver, count=count: (
                len(driver.find_elements("css selector", "#form-sortable-list [data-dnd-sortable]")) == count
            )
        )
    source = dash_duo.find_element('[data-dnd-sortable="form-sortable-2"]')
    source.find_element("css selector", "input").send_keys("Alice")
    handle = source.find_element("css selector", "[data-dnd-handle]")
    initial_top = source.rect["y"]
    initial_height = dash_duo.find_element("#form-sortable-list").rect["height"]
    dash_duo.driver.execute_script(
        """window.formDragTiming = {requests: 0, siblingMotion: false};
        const row = arguments[0];
        const timing = window.formDragTiming;
        const sampleMotion = () => {
            if (timing.release !== undefined) return;
            const siblings = row.parentElement.querySelectorAll('[data-dnd-sortable]:not([data-dnd-placeholder])');
            if ([...siblings].some(item => item !== row && item.getAnimations().some(a => a.playState === 'running'))) {
                timing.siblingMotion = true;
            }
            requestAnimationFrame(sampleMotion);
        };
        requestAnimationFrame(sampleMotion);
        document.addEventListener('pointermove', event => {
            if (event.buttons === 1 && timing.move === undefined) timing.move = performance.now();
        });
        window.addEventListener('pointerup', () => {
            if (timing.release === undefined) timing.release = performance.now();
        }, true);
        const fetch = window.fetch;
        window.fetch = function(input, ...args) {
            if (String(input).includes('_dash-update-component')) timing.requests++;
            return fetch.call(this, input, ...args);
        };
        new MutationObserver(() => {
            if (row.getAttribute('data-dnd-state') === 'dragging' && timing.started === undefined) {
                timing.started = performance.now();
            }
            if (timing.release !== undefined && row.getAttribute('data-dnd-state') !== 'dragging'
                && !row.hasAttribute('data-dnd-dragging') && timing.finished === undefined) {
                timing.finished = performance.now();
            }
        }).observe(row.parentElement, {attributes: true, childList: true, subtree: true});
        window.draggedFormRow = row;""",
        source,
    )
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(0, -3).pause(0.1).move_by_offset(0, -25).perform()
    try:
        wait.until(lambda _driver: source.rect["y"] < initial_top - 15)
        assert source.is_displayed()
        placeholder = dash_duo.find_element("#form-sortable-list [data-dnd-placeholder]")
        assert placeholder.get_attribute("aria-hidden") == "true"
        assert abs(placeholder.rect["height"] - source.rect["height"]) < 1
        assert abs(dash_duo.find_element("#form-sortable-list").rect["height"] - initial_height) < 1
        target = dash_duo.find_element('[data-dnd-sortable="form-sortable-0"]')
        ActionChains(dash_duo.driver).move_to_element(target).pause(0.3).release().perform()
    finally:
        ActionChains(dash_duo.driver).release().perform()
    wait.until(
        lambda driver: (
            driver.find_element("css selector", "#form-sortable-list [data-dnd-sortable]").get_attribute("data-dnd-sortable")
            == "form-sortable-2"
        )
    )
    assert dash_duo.find_element('[data-dnd-sortable="form-sortable-2"] input').get_attribute("value") == "Alice"
    assert len(dash_duo.find_elements("#form-sortable-list [data-dnd-sortable]")) == 3
    timing = dash_duo.driver.execute_script(
        """const t=window.formDragTiming;const row=document.querySelector('[data-dnd-sortable="form-sortable-2"]');
        return {start:t.started-t.move,end:t.finished-t.release,same:row===window.draggedFormRow,requests:t.requests,
            siblingMotion:t.siblingMotion,
            state:row.dataset.dndState, animations:row.getAnimations().map(a=>a.playState)};"""
    )
    print("Form drag timing (ms):", timing)
    assert timing["same"] is True
    assert timing["siblingMotion"] is True
    assert dash_duo.find_elements("#form-sortable-list [data-dnd-placeholder]") == []
    assert timing["requests"] == 0
    assert timing["animations"] == []
    assert timing["start"] < 200
    assert timing["end"] < 200

    # Repeat in the opposite direction without remounting or losing the input value.
    target = dash_duo.find_element('[data-dnd-sortable="form-sortable-1"]')
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(0, 3).pause(0.1).move_to_element(target).pause(
        0.2
    ).release().perform()
    wait.until(
        lambda driver: (
            driver.find_element("css selector", "#form-sortable-list [data-dnd-sortable]:last-child").get_attribute(
                "data-dnd-sortable"
            )
            == "form-sortable-2"
        )
    )
    assert source == dash_duo.find_element('[data-dnd-sortable="form-sortable-2"]')
    ActionChains(dash_duo.driver).click_and_hold(handle).move_by_offset(0, -60).pause(0.2).send_keys(
        Keys.ESCAPE
    ).release().perform()
    wait.until(
        lambda driver: (
            driver.find_element("css selector", "#form-sortable-list [data-dnd-sortable]:last-child").get_attribute(
                "data-dnd-sortable"
            )
            == "form-sortable-2"
        )
    )
    dash_duo.find_element("#form-sortable-add").click()
    wait.until(lambda _driver: len(dash_duo.find_elements("#form-sortable-list [data-dnd-sortable]")) == 4)
    dash_duo.find_element('[data-dnd-sortable="form-sortable-1"] .anticon-minus-circle').click()
    wait.until(lambda _driver: len(dash_duo.find_elements("#form-sortable-list [data-dnd-sortable]")) == 3)
    dash_duo.find_element("#form-sortable-submit").click()
    wait.until(
        lambda _driver: (
            json.loads(dash_duo.find_element("#sort-result").text)
            == {"users": [{"first": "", "last": ""}, {"first": "Alice", "last": ""}, {"first": "", "last": ""}]}
        )
    )
    assert dash_duo.get_logs() == []


def test_document_form_and_table_mount_drag_renderers(dash_duo):
    app = Dash(
        __name__,
        assets_folder=str(Path(__file__).parents[1] / "src/assets"),
        suppress_callback_exceptions=True,
    )
    configure_dash(app)
    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 30)
    for page, selector in [
        ("form", "#form-sortable-add"),
        ("table", '#table-drag-columns [data-dnd-sortable="name"]'),
    ]:
        dash_duo.driver.get(f"{dash_duo.server_url}/components/{page}")
        wait.until(lambda driver, page=page: driver.find_element("id", "content").get_attribute("data-route-ready") == page)
        dash_duo.wait_for_element(selector, timeout=30)
        assert dash_duo.get_logs() == []
