"""Exercise theme status badges through the rendered Dropdown menu."""

import socket

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


def test_sidebar_trigger_hover_keeps_opaque_background_in_both_themes(dash_duo, tmp_path):
    app = create_app({"TESTING": True})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    driver = dash_duo.driver
    driver.set_window_size(1440, 960)
    wait = WebDriverWait(driver, 20)
    wait.until(lambda browser: browser.find_elements(By.ID, "theme-trigger"))
    for mode in ("light", "dark"):
        ActionChains(driver).move_to_element(driver.find_element(By.ID, "theme-trigger")).perform()
        selector = f'.ant-dropdown:not(.ant-dropdown-hidden) [data-menu-id$="theme-{mode}"]'
        wait.until(lambda browser, target=selector: browser.find_elements(By.CSS_SELECTOR, target))
        driver.find_element(By.CSS_SELECTOR, selector).click()
        wait.until(
            lambda browser, dark=mode == "dark": (
                browser.execute_script("return document.documentElement.classList.contains('dark')") == dark
            )
        )
        for _ in range(2):
            trigger = driver.find_element(By.ID, "sider-trigger")
            expanded = trigger.get_attribute("aria-expanded")
            ActionChains(driver).move_to_element(trigger).perform()
            wait.until(
                lambda browser: browser.execute_script("""
                    const style = getComputedStyle(document.querySelector('#sider-trigger'));
                    const context = document.createElement('canvas').getContext('2d');
                    context.fillStyle = style.backgroundColor;
                    context.fillRect(0, 0, 1, 1);
                    return context.getImageData(0, 0, 1, 1).data[3] === 255 &&
                        style.backgroundImage.includes('linear-gradient(');
                """)
            )
            assert driver.execute_script("""
                const button = document.querySelector('#sider-trigger');
                const probe = document.createElement('span');
                probe.style.backgroundColor = 'var(--ant-color-bg-container)';
                button.appendChild(probe);
                const same = getComputedStyle(probe).backgroundColor === getComputedStyle(button).backgroundColor;
                probe.remove();
                return same;
            """)
            driver.save_screenshot(str(tmp_path / f"sidebar-hover-{mode}-{expanded}.png"))
            trigger.click()
            wait.until(
                lambda browser, previous=expanded: (
                    browser.find_element(By.ID, "sider-trigger").get_attribute("aria-expanded") != previous
                )
            )
    assert dash_duo.get_logs() == []


def test_theme_menu_badges_follow_selection_and_language_changes(dash_duo, tmp_path):
    app = create_app({"TESTING": True})
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        port = listener.getsockname()[1]
    dash_duo.start_server(app.state.dash, port=port)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 20)
    wait.until(lambda browser: browser.find_elements(By.ID, "theme-trigger"))

    def open_menu():
        ActionChains(driver).move_to_element(driver.find_element(By.ID, "theme-trigger")).perform()
        wait.until(lambda browser: browser.find_elements(By.CSS_SELECTOR, ".ant-dropdown:not(.ant-dropdown-hidden)"))

    def selected_badges():
        return driver.execute_script(
            """return [...document.querySelectorAll('[id^="theme-"][id$="-badge"]')]
                .filter(badge => badge.style.display !== 'none')
                .map(badge => badge.id);"""
        )

    for mode, expected in (
        ("light", ["theme-light-badge"]),
        ("dark", ["theme-dark-badge"]),
        ("system", ["theme-system-badge"]),
        ("compact", ["theme-system-badge", "theme-compact-badge"]),
        ("compact", ["theme-system-badge"]),
        ("happy", ["theme-system-badge", "theme-happy-badge"]),
        ("happy", ["theme-system-badge"]),
        ("dark", ["theme-dark-badge"]),
    ):
        open_menu()
        selector = f'.ant-dropdown:not(.ant-dropdown-hidden) [data-menu-id$="theme-{mode}"]'
        driver.find_element(By.CSS_SELECTOR, selector).click()
        wait.until(lambda browser, selected=expected: selected_badges() == selected)
        if mode in {"light", "dark"}:
            expected_background = "rgb(255, 255, 255)" if mode == "light" else "rgb(13, 17, 23)"
            wait.until(
                lambda browser, expected=expected_background: (
                    browser.execute_script("return getComputedStyle(document.querySelector('#content-scroll')).backgroundColor")
                    == expected
                )
            )
            header_style = driver.execute_script(
                """const style = getComputedStyle(document.querySelector('#header'));
                const canvas = document.createElement('canvas');
                const context = canvas.getContext('2d');
                context.fillStyle = style.backgroundColor;
                context.fillRect(0, 0, 1, 1);
                return {blur: style.backdropFilter, alpha: context.getImageData(0, 0, 1, 1).data[3],
                    image: style.backgroundImage, size: style.backgroundSize};"""
            )
            assert header_style["blur"] == "saturate(0.5) blur(12px)"
            if mode == "light":
                assert abs(header_style["alpha"] - 217) <= 1
                assert header_style["image"] == "none"
            else:
                assert abs(header_style["alpha"] - 184) <= 1
                assert "radial-gradient(" in header_style["image"]
                assert header_style["size"] == "4px 4px"
            wait.until(
                lambda browser: browser.execute_script(
                    "return Boolean(document.querySelector('.overview-source .token.keyword'))"
                )
            )
            assert driver.execute_script(
                "return getComputedStyle(document.querySelector('.overview-source .token.keyword')).color"
            ) == ("rgb(166, 38, 76)" if mode == "light" else "rgb(240, 164, 188)")
            for width, label in ((1440, "desktop"), (390, "mobile")):
                driver.set_window_size(width, 960)
                wait.until(
                    lambda browser, expected_width=width: browser.execute_script("return window.innerWidth") == expected_width
                )
                wait.until(
                    lambda browser: browser.execute_script(
                        """const bar = document.querySelector('#document-scrollbar');
                        const header = document.querySelector('#header');
                        return bar && !bar.hidden && Math.abs(bar.getBoundingClientRect().top
                            - header.getBoundingClientRect().bottom) < 1;"""
                    )
                )
                assert (
                    driver.execute_script("return getComputedStyle(document.querySelector('#content-scroll')).scrollbarWidth")
                    == "none"
                )
                driver.execute_script(
                    """const bar = document.querySelector('#document-scrollbar');
                    bar.scrollTop = bar.scrollHeight;"""
                )
                wait.until(
                    lambda browser: browser.execute_script(
                        """const content = document.querySelector('#content-scroll');
                        return Math.abs(content.scrollTop - content.scrollHeight + content.clientHeight) < 2;"""
                    )
                )
                ActionChains(driver).move_to_element(driver.find_element(By.ID, "home-link")).perform()
                geometry = driver.execute_script(
                    """const scroller = document.querySelector('#content-scroll');
                    const header = document.querySelector('#header').getBoundingClientRect();
                    scroller.scrollTop = 0;
                    const breadcrumb = document.querySelector('#page-header');
                    const initialTop = breadcrumb.getBoundingClientRect().top;
                    scroller.scrollTop = initialTop - header.height / 2;
                    const scrolledTop = breadcrumb.getBoundingClientRect().top;
                    const result = {top: scroller.getBoundingClientRect().top,
                        headerBottom: header.bottom, initialTop, scrolledTop};
                    return result;"""
                )
                assert geometry["top"] == 0
                assert geometry["initialTop"] > geometry["headerBottom"]
                assert 0 < geometry["scrolledTop"] < geometry["headerBottom"]
                driver.save_screenshot(str(tmp_path / f"{mode}-{label}-scrolled.png"))
                driver.execute_script("document.querySelector('#content-scroll').scrollTop = 0")
                wait.until(
                    lambda browser: browser.execute_script("return document.querySelector('#document-scrollbar').scrollTop") < 1
                )
                driver.save_screenshot(str(tmp_path / f"{mode}-{label}.png"))
                assert driver.execute_script("return document.documentElement.scrollWidth <= window.innerWidth")
            driver.set_window_size(1440, 960)

    initial_locale = driver.execute_script("return document.documentElement.lang")
    driver.find_element(By.ID, "language-trigger").click()
    wait.until(lambda browser: browser.execute_script("return document.documentElement.lang") != initial_locale)
    open_menu()
    wait.until(lambda browser: selected_badges() == ["theme-dark-badge"])

    trigger = driver.find_element(By.ID, "sider-trigger")
    assert trigger.get_attribute("aria-controls") == "sidebar-menu"
    control_style = driver.execute_script(
        """const button = document.querySelector('#sider-trigger');
        const style = getComputedStyle(button);
        return {width: style.width, height: style.height, radius: style.borderRadius,
            shadow: style.boxShadow, hitWidth: getComputedStyle(button, '::after').width};"""
    )
    assert control_style == {"width": "28px", "height": "28px", "radius": "6px", "shadow": "none", "hitWidth": "36px"}
    expanded = trigger.get_attribute("aria-expanded")
    ActionChains(driver).move_to_element_with_offset(trigger, 16, 0).click().perform()
    wait.until(lambda browser: trigger.get_attribute("aria-expanded") != expanded)
    trigger.send_keys(Keys.ENTER)
    wait.until(lambda browser: trigger.get_attribute("aria-expanded") == expanded)
    assert driver.execute_script("return getComputedStyle(document.querySelector('#sider-trigger')).outlineStyle") == "solid"

    driver.refresh()
    wait.until(lambda browser: browser.find_elements(By.ID, "theme-trigger"))
    open_menu()
    wait.until(lambda browser: selected_badges() == ["theme-dark-badge"])
