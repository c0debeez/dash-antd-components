"""Alignment controls stay inside narrow documentation cards."""

from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from src.layouts.layout.flex.layout import ALIGN_CALLBACK, align


def test_alignment_radios_wrap_without_overflowing_the_card(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(
        align(),
        id="alignment-card",
        style={"width": "100%", "maxWidth": 660, "padding": 24, "boxSizing": "border-box"},
    )
    exec(ALIGN_CALLBACK, {"app": app, "Input": Input, "Output": Output})  # noqa: S102 - displayed example callback.
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#flex-align-justify", timeout=30)
    driver = dash_duo.driver
    wait = WebDriverWait(driver, 10)
    for width in (1280, 720, 430, 320):
        driver.set_window_size(width, 900)
        assert driver.execute_script(
            """const card = document.querySelector('#alignment-card');
            const preview = document.querySelector('#flex-align-preview');
            const bounds = card.getBoundingClientRect();
            const controls = ['flex-align-justify', 'flex-align-items'].map(id => document.getElementById(id));
            return document.documentElement.scrollWidth <= innerWidth &&
                controls.every(control => {
                    const rect = control.getBoundingClientRect();
                    return rect.left >= bounds.left && rect.right <= bounds.right + 1 &&
                        getComputedStyle(control).flexWrap === 'wrap' &&
                        control.scrollWidth <= control.clientWidth + 1 &&
                        Array.from(control.querySelectorAll('label')).every(label => {
                            const option = label.getBoundingClientRect();
                            return option.left >= rect.left && option.right <= rect.right + 1;
                        });
                }) && Array.from(preview.children).every(button => {
                    const rect = button.getBoundingClientRect();
                    const parent = preview.getBoundingClientRect();
                    return rect.left >= parent.left && rect.right <= parent.right + 1;
                });"""
        ), width
        for value in ("space-evenly", "center", "flex-start"):
            option = next(
                item for item in driver.find_elements(By.CSS_SELECTOR, "#flex-align-justify label") if item.text == value
            )
            option.click()
            wait.until(
                lambda browser, value=value: (
                    browser.execute_script(
                        "return getComputedStyle(document.getElementById('flex-align-preview')).justifyContent"
                    )
                    == value
                )
            )
        for value in ("center", "flex-end", "flex-start"):
            option = next(item for item in driver.find_elements(By.CSS_SELECTOR, "#flex-align-items label") if item.text == value)
            option.click()
            wait.until(
                lambda browser, value=value: (
                    browser.execute_script("return getComputedStyle(document.getElementById('flex-align-preview')).alignItems")
                    == value
                )
            )
    assert dash_duo.get_logs() == []
