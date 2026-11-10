import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


@pytest.mark.parametrize(("theme", "direction"), [("light", "ltr"), ("dark", "rtl")])
def test_full_height_sidebar_and_workspace_header(dash_duo, tmp_path, theme, direction):
    driver = dash_duo.driver
    driver.set_window_size(1440, 1000)
    dash_duo.start_server(create_app({"TESTING": True}).state.dash)
    wait = WebDriverWait(driver, 30)
    wait.until(lambda browser: browser.find_element(By.ID, "content").get_attribute("data-route-ready") == "overview")
    driver.execute_script(
        """
        dash_clientside.set_props('preferences', {data: {
            theme: arguments[0], direction: arguments[1], locale: 'zh-cn', compact: false, happy: false
        }});
    """,
        theme,
        direction,
    )
    wait.until(
        lambda browser: browser.execute_script(
            "return document.documentElement.classList.contains(arguments[0]) && "
            "document.getElementById('usage-layout').closest('[dir]').dir === arguments[1]",
            theme,
            direction,
        )
    )

    def aligned():
        return driver.execute_script("""
            const sider = document.getElementById('sider').getBoundingClientRect();
            const header = document.getElementById('header').getBoundingClientRect();
            const brand = document.getElementById('home-link').getBoundingClientRect();
            const menu = document.getElementById('sidebar-menu').getBoundingClientRect();
            const overlap = Math.min(sider.right, header.right) - Math.max(sider.left, header.left);
            return Math.abs(sider.top) < 1 && Math.abs(header.top) < 1 &&
                Math.abs(sider.height - innerHeight) < 1 && overlap < 1 &&
                Math.abs(brand.top) < 1 && Math.abs(menu.top - brand.bottom) < 1 &&
                header.left >= -1 && header.right <= innerWidth + 1 &&
                document.documentElement.scrollWidth <= innerWidth;
        """)

    for width in (1440, 900, 390):
        driver.set_window_size(width, 900)
        wait.until(lambda browser: aligned())
        for collapsed in (True, False, True):
            driver.execute_script("dash_clientside.set_props('sider', {collapsed: arguments[0]})", collapsed)
            wait.until(
                lambda browser, expected=collapsed: browser.execute_script(
                    """
                const sider = document.getElementById('sider');
                return Math.abs(sider.getBoundingClientRect().width - (arguments[0] ? 80 : 280)) < 1;
            """,
                    expected,
                )
            )
            assert aligned()
            trigger = dash_duo.find_element("#sider-trigger")
            assert trigger.is_displayed()
            brand_name = dash_duo.find_element(".usage-brand-name")
            assert brand_name.is_displayed() is not collapsed
            driver.save_screenshot(str(tmp_path / f"shell-{theme}-{direction}-{width}-{collapsed}.png"))

    # The actual header control remains reachable on a narrow workspace.
    dash_duo.find_element("#sider-trigger").click()
    wait.until(
        lambda browser: browser.execute_script(
            "return document.getElementById('sider-trigger').getAttribute('aria-expanded') === 'true'"
        )
    )
    dash_duo.find_element("#sider-trigger").click()
    wait.until(
        lambda browser: browser.execute_script(
            "return document.getElementById('sider-trigger').getAttribute('aria-expanded') === 'false'"
        )
    )
    assert dash_duo.get_logs() == []


def test_native_sidebar_and_menu_persistence_survives_reload(dash_duo):
    driver = dash_duo.driver
    driver.set_window_size(1440, 1000)
    dash_duo.start_server(create_app({"TESTING": True}).state.dash)
    wait = WebDriverWait(driver, 30)

    def expanded(value):
        wait.until(lambda browser: browser.find_element(By.ID, "sider-trigger").get_attribute("aria-expanded") == value)

    expanded("true")
    titles = driver.find_elements(By.CSS_SELECTOR, "#sidebar-menu > .ant-menu-submenu > .ant-menu-submenu-title")
    for title in titles[:2]:
        title.click()
    wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#sidebar-menu > .ant-menu-submenu-open")) == 2)
    driver.refresh()
    expanded("true")
    wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#sidebar-menu > .ant-menu-submenu-open")) == 2)
    dash_duo.find_element("#sider-trigger").click()
    expanded("false")
    driver.refresh()
    expanded("false")
    dash_duo.find_element("#sider-trigger").click()
    expanded("true")
    wait.until(lambda browser: len(browser.find_elements(By.CSS_SELECTOR, "#sidebar-menu > .ant-menu-submenu-open")) == 2)
    driver.refresh()
    expanded("true")
    assert driver.execute_script("""
        const keys = Object.keys(localStorage);
        return keys.some(key => key.includes('sider.collapsed')) &&
            keys.some(key => key.includes('sidebar-menu.openKeys')) &&
            !keys.includes('sidebar-collapse-state');
    """)
    assert dash_duo.get_logs() == []
