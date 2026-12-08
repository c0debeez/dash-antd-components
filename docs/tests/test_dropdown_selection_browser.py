from shutil import copy

from dash import Dash, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.navigation.dropdown import register_selection_actions
from src.config import ASSETS_PATH
from src.layouts.navigation.dropdown.layout import DEMOS


def test_dropdown_selection_actions(dash_duo, tmp_path):
    demo = next(demo for demo in DEMOS if demo.id == "dropdown-selection-actions")
    copy(ASSETS_PATH / "js" / "dropdown-selection.js", tmp_path)
    app = Dash(__name__, assets_folder=str(tmp_path))
    app.layout = html.Div([html.Button("Outside", id="outside"), demo.layout_for("en-us")])
    register_selection_actions(app)
    dash_duo.start_server(app)

    text = dash_duo.wait_for_element("#dropdown-selection-text")
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 5)
    popup = (By.CSS_SELECTOR, ".dropdown-selection-popup")

    def select_word():
        return driver.execute_script(
            """
            const p = arguments[0], node = p.firstChild, start = node.textContent.indexOf("Alice");
            const selection = window.getSelection(), range = new Range();
            range.setStart(node, start);
            range.setEnd(node, start + 5);
            selection.removeAllRanges();
            selection.addRange(range);
            p.dispatchEvent(new PointerEvent("pointerup", {bubbles: true}));
            const rect = range.getBoundingClientRect();
            return [rect.left + rect.width / 2, rect.bottom];
            """,
            text,
        )

    for index, action in enumerate(("Mask keyword", "Mark keyword", "Search keyword")):
        x, y = select_word()
        menu = wait.until(EC.visibility_of_element_located(popup))
        rect = menu.rect
        assert abs(rect["x"] + rect["width"] / 2 - x) < 3
        assert y <= rect["y"] <= y + 20
        menu.find_elements(By.CSS_SELECTOR, "[role=menuitem]")[index].click()
        dash_duo.wait_for_contains_text(".ant-message", f"{action}: Alice")
        wait.until(EC.invisibility_of_element_located(popup))
        assert driver.execute_script("return window.getSelection().rangeCount") == 0

    select_word()
    wait.until(EC.visibility_of_element_located(popup))
    dash_duo.find_element("#outside").click()
    wait.until(EC.invisibility_of_element_located(popup))
    assert not dash_duo.get_logs()
