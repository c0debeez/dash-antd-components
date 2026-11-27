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


def test_sidebar_ignores_stale_open_keys_but_restores_collapse_state(dash_duo):
    driver = dash_duo.driver
    driver.set_window_size(1440, 1000)
    dash_duo.start_server(create_app({"TESTING": True}).state.dash)
    wait = WebDriverWait(driver, 30)

    def expanded(value):
        wait.until(lambda browser: browser.find_element(By.ID, "sider-trigger").get_attribute("aria-expanded") == value)

    driver.execute_script("""
        localStorage.setItem('_dash_persistence.sidebar-menu.openKeys.true',
            JSON.stringify([['group-data-display'], []]));
    """)
    driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": """
                window.openSidebarGroups = [];
                new MutationObserver(() => {
                    document.querySelectorAll('#sidebar-menu > .ant-menu-submenu-open > .ant-menu-submenu-title')
                        .forEach(title => {
                            if (!window.openSidebarGroups.includes(title.textContent)) {
                                window.openSidebarGroups.push(title.textContent);
                            }
                        });
                }).observe(document, {attributes: true, childList: true, subtree: true});
            """
        },
    )
    driver.refresh()
    expanded("true")
    wait.until(lambda browser: browser.find_element(By.ID, "content").get_attribute("data-route-ready") == "overview")
    assert driver.execute_script("return window.openSidebarGroups") == []

    # A deep link still opens its own parent, not the previously stored group.
    driver.get(f"{dash_duo.server_url}/components/button")
    wait.until(
        lambda browser: browser.find_elements(
            By.CSS_SELECTOR, '#sidebar-menu > .ant-menu-submenu-open a[href="/components/button"]'
        )
    )
    assert driver.execute_script("return window.openSidebarGroups") == ["通用"]

    dash_duo.find_element("#sider-trigger").click()
    expanded("false")
    driver.refresh()
    expanded("false")
    dash_duo.find_element("#sider-trigger").click()
    expanded("true")
    assert driver.execute_script("""
        const keys = Object.keys(localStorage);
        return keys.some(key => key.includes('sider.collapsed')) && !keys.includes('sidebar-collapse-state');
    """)
    assert dash_duo.get_logs() == []
