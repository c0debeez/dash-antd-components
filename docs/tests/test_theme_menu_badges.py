"""Exercise theme status badges through the rendered Dropdown menu."""

import socket

from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from src import create_app


def test_theme_menu_badges_follow_selection_and_language_changes(dash_duo):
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

    initial_locale = driver.execute_script("return document.documentElement.lang")
    driver.find_element(By.ID, "language-trigger").click()
    wait.until(lambda browser: browser.execute_script("return document.documentElement.lang") != initial_locale)
    open_menu()
    wait.until(lambda browser: selected_badges() == ["theme-dark-badge"])

    driver.refresh()
    wait.until(lambda browser: browser.find_elements(By.ID, "theme-trigger"))
    open_menu()
    wait.until(lambda browser: selected_badges() == ["theme-dark-badge"])
