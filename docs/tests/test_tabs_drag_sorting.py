import subprocess
from pathlib import Path

from dash import Dash, Input, Output, html
from selenium.webdriver import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.navigation.tabs import register_callbacks
from src.layouts.navigation.tabs.layout import draggable_tabs

ASSETS = str(Path(__file__).parents[1] / "src/assets")


def test_tabs_clientside_sorting():
    script = Path(__file__).parent / "js/tabs-drag-sorting.cjs"
    subprocess.run(["node", str(script)], check=True, capture_output=True, text=True)  # noqa: S603, S607


def test_draggable_tabs_keep_active_indicator_aligned(dash_duo):
    app = Dash(__name__, assets_folder=ASSETS, suppress_callback_exceptions=True)
    app.layout = html.Div([draggable_tabs(), html.Pre(id="tab-order")])
    register_callbacks(app)
    app.clientside_callback(
        "items => items.map(item => item.key).join(',')",
        Output("tab-order", "children"),
        Input("tabs-draggable-demo", "items"),
    )

    dash_duo.start_server(app)
    source = dash_duo.wait_for_element('[data-dnd-sortable="tabs-draggable-1"]', timeout=30)
    target = dash_duo.find_element('[data-dnd-sortable="tabs-draggable-3"]')
    ActionChains(dash_duo.driver).click_and_hold(source).move_by_offset(3, 0).pause(0.1).move_to_element(
        target
    ).pause(0.2).release().perform()

    dash_duo.wait_for_text_to_equal("#tab-order", "2,3,1")

    def aligned(driver, expected_active):
        tabs = driver.find_elements(By.CSS_SELECTOR, "#tabs-draggable-demo .ant-tabs-tab")
        if [tab.text for tab in tabs] != ["标签页 2", "标签页 3", "标签页 1"]:
            return False
        active = driver.find_element(By.CSS_SELECTOR, "#tabs-draggable-demo .ant-tabs-tab-active")
        ink = driver.find_element(By.CSS_SELECTOR, "#tabs-draggable-demo .ant-tabs-ink-bar")
        active_rect = active.rect
        ink_rect = ink.rect
        return (
            active.text == expected_active
            and active_rect["x"] - 2 <= ink_rect["x"]
            and ink_rect["x"] + ink_rect["width"] <= active_rect["x"] + active_rect["width"] + 2
        )

    WebDriverWait(dash_duo.driver, 5).until(lambda driver: aligned(driver, "标签页 1"))
    dash_duo.find_element('[data-dnd-sortable="tabs-draggable-3"]').click()
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: aligned(driver, "标签页 3"))
    assert "标签页 3 的内容" in dash_duo.find_element("#tabs-draggable-demo").text
    assert dash_duo.get_logs() == []
