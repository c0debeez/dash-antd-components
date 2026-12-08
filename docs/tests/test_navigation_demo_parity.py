from pathlib import Path
from typing import Literal

from dash import Dash, dcc, html
from selenium.common.exceptions import TimeoutException
from selenium.webdriver import ActionChains, Keys
from selenium.webdriver.common.by import By
from selenium.webdriver.remote.webelement import WebElement
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait
from src.callbacks.navigation import anchor as anchor_callbacks
from src.callbacks.navigation import dropdown as dropdown_callbacks
from src.callbacks.navigation.tabs import register_tab_edits
from src.layouts.navigation.anchor.layout import DEMOS as ANCHOR_DEMOS
from src.layouts.navigation.breadcrumb.layout import DEMOS as BREADCRUMB_DEMOS
from src.layouts.navigation.dropdown.layout import DEMOS as DROPDOWN_DEMOS
from src.layouts.navigation.menu.layout import DEMOS as MENU_DEMOS
from src.layouts.navigation.pagination.layout import DEMOS as PAGINATION_DEMOS
from src.layouts.navigation.steps.layout import DEMOS as STEPS_DEMOS
from src.layouts.navigation.tabs.layout import DEMOS as TABS_DEMOS

DEMOS = {
    demo.id: demo
    for demos in (ANCHOR_DEMOS, BREADCRUMB_DEMOS, DROPDOWN_DEMOS, MENU_DEMOS, PAGINATION_DEMOS, STEPS_DEMOS, TABS_DEMOS)
    for demo in demos
}


def start_demos(dash_duo, assets, *names, register=None):
    written = set()
    for name in names:
        javascript = DEMOS[name].javascript_source
        if javascript and javascript not in written:
            (assets / f"{name}.js").write_text(javascript, encoding="utf-8")
            written.add(javascript)
    app = Dash(__name__, assets_folder=str(assets), suppress_callback_exceptions=True)
    app.layout = html.Div([dcc.Store(id="locale", data="zh-cn"), *(DEMOS[name].layout_for() for name in names)])
    if register:
        register(app)
    dash_duo.start_server(app)
    return WebDriverWait(dash_duo.driver, 8)


def first_visible(browser, locator, text=None) -> WebElement | Literal[False]:
    for element in browser.find_elements(*locator):
        if element.is_displayed() and (text is None or element.text == text):
            return element
    return False


def test_navigation_specs_expose_code_and_keep_dash_cards():
    for demo in DEMOS.values():
        demo.layout_for().to_plotly_json()
    for name, by in (
        ("anchor-target-offset", "ResizeObserver"),
        ("breadcrumb-style-class", "stylesByItemCount"),
        ("menu-custom-popup", "item.children"),
        ("pagination-custom-size-changer", "valueAsNumber"),
        ("steps-custom-progress-dot", "dac.Popover"),
        ("tabs-overflow-popup", "restTabs"),
    ):
        assert by in DEMOS[name].javascript_source
    for name in ("tabs-editable", "tabs-size", "tabs-custom-add"):
        assert "register_tab_edits(app," in DEMOS[name].python_source
        assert "navigationParityTabs" in DEMOS[name].javascript_source
    assert "show_button_message" in DEMOS["dropdown-button"].python_source
    assert "register_selection_actions" not in DEMOS["dropdown-button"].python_source

    markdown = Path(__file__).resolve().parents[1] / "src/resources/markdown/navigation"
    for page, before, after in (
        ("breadcrumb", "breadcrumb-routes", "breadcrumb-style-class"),
        ("pagination", "pagination-item-render", "pagination-custom-size-changer"),
        ("tabs", "tabs-placement", "tabs-overflow-popup"),
    ):
        source = (markdown / f"{page}.md").read_text(encoding="utf-8")
        assert source.index(f"<!-- demo:{before} -->") < source.index(f"<!-- demo:{after} -->")
    for demo in DEMOS.values():
        if demo.source == "dash" or demo.id in {"anchor-hash-navigation", "dropdown-selection-actions"}:
            assert f"<!-- demo:{demo.id} -->" in (markdown / f"{demo.page}.md").read_text(encoding="utf-8")


def test_menu_popup_children_render_and_select(dash_duo, tmp_path):
    wait = start_demos(dash_duo, tmp_path, "menu-custom-popup")
    trigger = wait.until(EC.visibility_of_element_located((By.XPATH, '//*[@role="menuitem" and normalize-space(.)="功能"]')))
    ActionChains(dash_duo.driver).move_to_element(trigger).perform()
    try:
        grid = wait.until(lambda driver: first_visible(driver, (By.CSS_SELECTOR, "[data-menu-navigation-grid]")))
    except TimeoutException as exc:
        raise AssertionError(f"Menu did not show its custom grid; browser logs: {dash_duo.get_logs()}") from exc
    items = grid.find_elements(By.CSS_SELECTOR, "[role=menuitem]")
    assert len(items) == 3
    assert "快速开始" in items[0].text
    items[0].click()
    assert items[0].get_attribute("data-menu-id")
    assert not dash_duo.get_logs()


def test_tab_edit_buttons_can_be_used_repeatedly(dash_duo, tmp_path):
    def register(app):
        register_tab_edits(app, "tabs-editable-demo")
        register_tab_edits(app, "tabs-custom-add-demo", "tabs-custom-add-button")

    wait = start_demos(dash_duo, tmp_path, "tabs-editable", "tabs-custom-add", register=register)
    tabs = "#tabs-editable-demo"
    dash_duo.wait_for_element(f"{tabs} .ant-tabs-nav-add")
    for index in range(1, 4):
        dash_duo.find_element(f"{tabs} .ant-tabs-nav-add").click()
        active = f'{tabs} [id$="-tab-new-tab-{index}"][aria-selected=true]'
        wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, active)))
        assert len(dash_duo.find_elements(f"{tabs} [role=tab]")) == 3 + index

    dash_duo.find_element(f"{tabs} .ant-tabs-tab-active .ant-tabs-tab-remove").click()
    wait.until(EC.visibility_of_element_located((By.CSS_SELECTOR, f'{tabs} [id$="-tab-new-tab-2"][aria-selected=true]')))
    for index in range(1, 3):
        dash_duo.find_element("#tabs-custom-add-button").click()
        dash_duo.wait_for_element(f'#tabs-custom-add-demo [id$="-tab-new-tab-{index}"][aria-selected=true]')
    assert not dash_duo.get_logs()


def test_tab_overflow_search_and_bare_svg(dash_duo, tmp_path):
    wait = start_demos(dash_duo, tmp_path, "tabs-overflow-popup", "tabs-icon")
    more = dash_duo.wait_for_element("#tabs-overflow-search-demo .ant-tabs-nav-more")
    more.click()
    search = dash_duo.wait_for_element('input[type="search"]')
    search.send_keys("unknown")
    dash_duo.wait_for_contains_text('[role="status"]', "未找到匹配的标签页")
    search.send_keys(Keys.CONTROL, "a", Keys.BACKSPACE)
    search.send_keys("tab-28")
    dash_duo.wait_for_element('[role="option"][aria-disabled=true]')
    search.send_keys(Keys.CONTROL, "a", Keys.BACKSPACE)
    search.send_keys("tab-29")
    dash_duo.wait_for_element('[role="option"]:not([aria-disabled=true])').click()
    wait.until(lambda driver: more.get_attribute("aria-expanded") == "false")
    assert dash_duo.wait_for_element('#tabs-overflow-search-demo [role="tabpanel"][aria-hidden=false]').text == "Tab-29"
    more.click()
    assert dash_duo.wait_for_element('input[type="search"]').get_attribute("value") == ""
    dash_duo.wait_for_element('[data-node-key="3"] .ant-tabs-tab-icon > svg')
    assert not dash_duo.get_logs()


def test_dropdown_hover_selection_and_button_notifications(dash_duo, tmp_path):
    wait = start_demos(
        dash_duo,
        tmp_path,
        "dropdown-controlled",
        "dropdown-selectable",
        "dropdown-button",
        register=dropdown_callbacks.register_callbacks,
    )
    driver = dash_duo.driver
    trigger = dash_duo.wait_for_element("#dropdown-controlled-trigger")
    ActionChains(driver).move_to_element(trigger).perform()
    menu = (By.CSS_SELECTOR, ".ant-dropdown:not(.ant-dropdown-hidden) .ant-dropdown-menu-item")

    def visible_items(browser):
        return [item for item in browser.find_elements(*menu) if item.is_displayed()]

    for label in ("点击后不关闭菜单", "点击后仍不关闭菜单", "点击后关闭菜单"):
        wait.until(lambda browser, label=label: first_visible(browser, menu, label)).click()
    wait.until(lambda browser: not visible_items(browser))
    selected = dash_duo.wait_for_element("#dropdown-selectable-trigger")
    ActionChains(driver).move_to_element(selected).perform()
    wait.until(lambda browser: len(visible_items(browser)) == 3)
    items = visible_items(driver)
    assert "ant-dropdown-menu-item-selected" in (items[2].get_attribute("class") or "")
    items[0].click()
    dash_duo.wait_for_contains_text("#dropdown-selectable-output", "1")
    dash_duo.find_element("#dropdown-button-demo button").click()
    dash_duo.wait_for_contains_text(".ant-message", "点击了主按钮。")
    ActionChains(driver).move_to_element(dash_duo.find_elements("#dropdown-button-demo button")[1]).perform()
    wait.until(lambda browser: first_visible(browser, menu, "第 1 个菜单项")).click()
    dash_duo.wait_for_contains_text(".ant-message", "点击了菜单项。")
    assert not dash_duo.get_logs()


def test_pagination_accepts_nonpreset_integer(dash_duo, tmp_path):
    start_demos(dash_duo, tmp_path, "pagination-custom-size-changer")
    number = dash_duo.wait_for_element('.ant-pagination input[type="number"]')
    number.send_keys(Keys.CONTROL, "a", Keys.BACKSPACE)
    number.send_keys("37", Keys.TAB)
    dash_duo.wait_for_element(".ant-pagination [title='14']")
    assert dash_duo.find_element('.ant-pagination input[type="number"]').get_attribute("value") == "37"
    assert not dash_duo.get_logs()


def test_anchor_measures_resized_header(dash_duo, tmp_path):
    wait = start_demos(
        dash_duo, tmp_path, "anchor-target-offset", "anchor-on-click", register=anchor_callbacks.register_callbacks
    )
    driver = dash_duo.driver

    def open_third_section():
        dash_duo.wait_for_element('.anchor-offset-viewport a[href="#anchor-offset-part-3"]').click()
        wait.until(
            lambda browser: browser.execute_script(
                """
                const target = document.getElementById("anchor-offset-part-3").getBoundingClientRect();
                const header = document.getElementById("anchor-offset-header").getBoundingClientRect();
                return Math.abs(target.top - header.bottom) <= 2;
                """
            )
        )

    open_third_section()
    driver.execute_script(
        """
        document.getElementById("anchor-offset-header").style.height = "188px";
        document.querySelector(".anchor-offset-viewport").scrollTop = 0;
        """
    )
    open_third_section()
    old_hash = driver.execute_script("return location.hash")
    dash_duo.wait_for_element('#anchor-click-scope a[href="#anchor-static"]').click()
    dash_duo.wait_for_contains_text("#anchor-click-output", "clickedLink=#anchor-static")
    assert driver.execute_script("return location.hash") == old_hash
    assert not dash_duo.get_logs()


def test_breadcrumb_routes_and_steps_popover(dash_duo, tmp_path):
    start_demos(
        dash_duo,
        tmp_path,
        "breadcrumb-routes",
        "breadcrumb-params",
        "breadcrumb-style-class",
        "steps-custom-progress-dot",
    )
    driver = dash_duo.driver
    dash_duo.wait_for_element('.ant-breadcrumb a[href="#/home"]')
    trigger = dash_duo.wait_for_element(".ant-breadcrumb-overlay-link")
    ActionChains(driver).move_to_element(trigger).perform()
    dash_duo.wait_for_element('a[href="#/home/user/user2"]')
    dash_duo.wait_for_contains_text('.ant-breadcrumb[aria-label="Breadcrumb with Function"]', "Breadcrumb")
    styled = dash_duo.find_element('.ant-breadcrumb[aria-label="Breadcrumb with Function"]')
    assert styled.value_of_css_property("border-top-width") == "1px"
    dot = dash_duo.wait_for_element(".ant-steps-item-icon")
    ActionChains(driver).move_to_element(dot).perform()
    dash_duo.wait_for_contains_text(".ant-popover:not(.ant-popover-hidden)", "finish")
    assert not dash_duo.get_logs()
