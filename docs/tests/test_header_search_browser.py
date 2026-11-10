"""Search decoration and platform shortcuts must preserve navigation and mobile layout."""

import json

import pytest
from dash import Dash, Input, Output, html
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from src import create_app


def test_lazy_border_beam_preserves_child_callbacks(dash_duo):
    app = Dash(__name__)
    app.layout = dac.BorderBeam(
        [dac.Input(id="beam-input", value="initial"), html.Div(id="beam-output")],
        id="beam-host",
    )
    app.clientside_callback(
        "value => value",
        Output("beam-output", "children"),
        Input("beam-input", "value"),
    )
    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#beam-output", "initial")
    dash_duo.wait_for_element("#beam-host .ant-border-beam")
    dash_duo.find_element("#beam-input").send_keys(" changed")
    dash_duo.wait_for_text_to_equal("#beam-output", "initial changed")
    assert dash_duo.get_logs() == []


@pytest.mark.parametrize(
    ("platform", "label", "title", "modifier"),
    [("MacIntel", "\u2318 K", "Command+K", "metaKey"), ("Win32", "Ctrl K", "Ctrl+K", "ctrlKey")],
)
def test_header_search_beam_and_shortcut(dash_duo, tmp_path, platform, label, title, modifier):
    dash_duo.driver.execute_cdp_cmd(
        "Page.addScriptToEvaluateOnNewDocument",
        {
            "source": (
                f"Object.defineProperty(navigator, 'platform', {{get: () => {json.dumps(platform)}}});"
                "Object.defineProperty(navigator, 'userAgentData', {get: () => undefined});"
            )
        },
    )
    dash_duo.driver.set_window_size(1440, 1000)
    dash_duo.start_server(create_app({"TESTING": True}).state.dash)
    wait = WebDriverWait(dash_duo.driver, 30)
    wait.until(lambda driver: driver.find_element(By.ID, "search-shortcut").text == label)
    assert dash_duo.find_element("#search-shortcut").get_attribute("title") == title
    beam = dash_duo.wait_for_element("#search-beam .ant-border-beam")
    assert dash_duo.driver.execute_script(
        """
        const resources = performance.getEntriesByType('resource');
        return resources.filter(item => new URL(item.name).pathname.endsWith('/async-form-controls.js')).length === 1
            && !resources.some(item => new URL(item.name).pathname.includes('/async-border-beam'));
        """
    )
    assert len(dash_duo.find_elements("#search-beam .ant-border-beam")) == 1
    assert dash_duo.driver.execute_script("return getComputedStyle(arguments[0]).pointerEvents", beam) == "none"
    assert dash_duo.driver.execute_script(
        """
        const style = getComputedStyle(arguments[0], '::before');
        const height = document.getElementById('search-beam').getBoundingClientRect().height;
        return parseFloat(style.width) < height && parseFloat(style.height) < height;
        """,
        beam,
    )
    assert dash_duo.driver.execute_script(
        """
        const host = document.getElementById('search-beam');
        const input = host.querySelector('.ant-input-affix-wrapper');
        const a = host.getBoundingClientRect();
        const b = input.getBoundingClientRect();
        return ['top', 'left', 'width', 'height'].every(key => Math.abs(a[key] - b[key]) < 1);
        """
    )
    for phase in (0.2, 0.7):
        assert dash_duo.driver.execute_async_script(
            """
            const [beam, phase, done] = arguments;
            const animation = beam.getAnimations({subtree: true}).find(item =>
                item.animationName?.includes('antBorderBeamMove'));
            if (!animation) return done(false);
            animation.pause();
            animation.currentTime = animation.effect.getTiming().duration * phase;
            requestAnimationFrame(() => requestAnimationFrame(() => done(true)));
            """,
            beam,
            phase,
        )
        beam.screenshot(str(tmp_path / f"search-beam-{phase}.png"))
    dash_duo.driver.execute_script("arguments[0].getAnimations({subtree: true}).forEach(animation => animation.play())", beam)
    assert dash_duo.driver.execute_script(
        """
        const event = new KeyboardEvent('keydown', {key: 'k', [arguments[0]]: true, bubbles: true, cancelable: true});
        window.dispatchEvent(event);
        return event.defaultPrevented && window.dashAntdFunctions.search.input() === document.activeElement;
        """,
        modifier,
    )
    dash_duo.driver.switch_to.active_element.send_keys("button")
    wait.until(lambda driver: not driver.find_element(By.ID, "search-results-panel").get_property("hidden"))
    assert dash_duo.find_element("#search-results [data-search-key='button']")
    assert not dash_duo.driver.execute_script(
        "return document.getElementById('search-beam').contains(document.getElementById('search-results-panel'))"
    )
    dash_duo.driver.save_screenshot(str(tmp_path / "search-light.png"))
    dash_duo.driver.execute_script(
        """dash_clientside.set_props('preferences', {data: {
            theme: 'dark', locale: 'en-us', direction: 'ltr', compact: false, happy: false
        }});"""
    )
    wait.until(lambda driver: driver.execute_script("return document.documentElement.classList.contains('dark')"))
    wait.until(lambda driver: driver.find_element(By.ID, "search-query").get_attribute("data-locale") == "en-us")
    dash_duo.driver.execute_async_script(
        """
        const done = arguments[0];
        const transitions = document.getAnimations().filter(animation =>
            String(animation.effect?.pseudoElement).includes('view-transition'));
        Promise.all(transitions.map(animation => animation.finished.catch(() => {}))).then(done);
        """
    )
    assert dash_duo.find_element("#search-shortcut").text == label
    dash_duo.driver.save_screenshot(str(tmp_path / "search-dark.png"))
    dash_duo.driver.execute_script("window.dashAntdFunctions.search.close(true)")
    dash_duo.driver.set_window_size(390, 844)
    dash_duo.find_element("#search-button-mobile").click()
    wait.until(lambda driver: driver.execute_script("return window.dashAntdFunctions.search.input() === document.activeElement"))
    bounds = dash_duo.find_element("#search-beam").rect
    assert bounds["width"] > 100
    assert bounds["x"] >= 0
    assert bounds["x"] + bounds["width"] <= dash_duo.driver.execute_script("return window.innerWidth")
    assert not dash_duo.find_element("#search-shortcut").is_displayed()
    dash_duo.driver.save_screenshot(str(tmp_path / "search-mobile.png"))
    assert dash_duo.get_logs() == []
