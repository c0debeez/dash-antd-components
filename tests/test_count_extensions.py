from __future__ import annotations

import json
from pathlib import Path

from dash import Dash
from dash.development.base_component import Component
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac
from docs import create_app
from docs.catalog import PAGES_BY_KEY
from docs.examples.extensions.count_up import DEMOS as COUNT_UP_DEMOS
from docs.examples.extensions.count_up import register_callbacks as register_count_up
from docs.examples.extensions.countdown import DEMOS as COUNTDOWN_DEMOS
from docs.examples.extensions.countdown import register_callbacks as register_countdown
from docs.i18n import COUNT_UP_API_DESCRIPTIONS, COUNTDOWN_API_DESCRIPTIONS, demo_text, page_title

ROOT = Path(__file__).resolve().parents[1]


def test_count_extensions_are_documented_and_lazy_loaded():
    assert PAGES_BY_KEY["count-up"].components == ("CountUp",)
    assert PAGES_BY_KEY["countdown"].components == ("CountDown",)
    assert all(isinstance(demo.layout(), Component) for demo in (*COUNT_UP_DEMOS, *COUNTDOWN_DEMOS))
    assert any("async-count" in item["relative_package_path"] for item in dac.CountUp._js_dist)
    assert any("async-count" in item["relative_package_path"] for item in dac.CountDown._js_dist)
    assert page_title(PAGES_BY_KEY["count-up"], "en-us") == "CountUp"
    assert page_title(PAGES_BY_KEY["countdown"], "en-us") == "CountDown"


def test_count_extension_api_translations_cover_generated_props():
    generated = json.loads((ROOT / "docs/_generated/api.json").read_text(encoding="utf-8"))["components"]
    for name, translated in (
        ("CountUp", COUNT_UP_API_DESCRIPTIONS),
        ("CountDown", COUNTDOWN_API_DESCRIPTIONS),
    ):
        props = {item["property"] for item in generated[name]["props"]}
        assert set(translated) == props
        assert all(chinese and english for chinese, english in translated.values())


def test_count_extension_callbacks_are_registered():
    app = Dash(__name__)
    register_count_up(app)
    register_countdown(app)

    assert "count-up-control.operation" in app.callback_map
    assert "count-up-output.code" in app.callback_map
    assert "countdown-control.operation" in app.callback_map
    assert "countdown-output.code" in app.callback_map
    assert "..countdown-ten-second.date...countdown-ten-second.operation.." in app.callback_map
    assert "countdown-ten-second-output.children" in app.callback_map
    assert "countdown-notice-container.children" in app.callback_map
    assert "..countdown-notice-button.children...countdown-notice-button.disabled.." in app.callback_map


def test_countdown_tick_updates_are_opt_in():
    source = (ROOT / "src/components/fragments/CountDown.tsx").read_text(encoding="utf-8")
    assert "emitTicks = false" in source
    assert "onTick={emitTicks ?" in source


def test_countdown_output_state_is_not_forwarded_to_the_dom():
    source = (ROOT / "src/components/fragments/CountDown.tsx").read_text(encoding="utf-8")

    for prop in ("status", "total", "days", "hours", "minutes", "seconds", "milliseconds", "completed"):
        assert f"{prop}: _{prop}" in source


def test_countdown_classic_dash_examples_are_documented():
    demos = {demo.id: demo for demo in COUNTDOWN_DEMOS}

    assert {"countdown-ten-second", "countdown-notice"} <= demos.keys()
    assert "emitTicks=True" in demos["countdown-ten-second"].python_source
    assert 'Output("countdown-ten-second", "date")' in demos["countdown-ten-second"].python_callback
    assert "disabled=True" in demos["countdown-notice"].python_callback
    assert 'Output("countdown-notice-button", "disabled")' in demos["countdown-notice"].python_callback
    assert "巴拉巴拉" not in demos["countdown-notice"].python_callback
    assert demo_text(demos["countdown-notice"], "en-us") == (
        "Classic Use Case",
        "Unlock the user-notice confirmation button when the countdown completes",
    )


def test_count_up_fefferystyle_examples_are_documented():
    demos = {demo.id: demo for demo in COUNT_UP_DEMOS}

    assert {"count-up-basic", "count-up-duration", "count-up-formatting"} <= demos.keys()
    assert "end=99999" in demos["count-up-basic"].python_source
    assert "end=-99999" in demos["count-up-basic"].python_source
    assert demos["count-up-duration"].python_source.count("duration=5") == 2
    assert "enableScrollSpy" not in demos["count-up-basic"].python_source
    assert "enableScrollSpy" not in demos["count-up-duration"].python_source

    source = (ROOT / "src/components/fragments/CountUp.tsx").read_text(encoding="utf-8")
    assert "enableScrollSpy = true" in source
    assert "scrollSpyDelay = 0" in source
    assert "scrollSpyOnce = true" in source
    assert "if (enableScrollSpy || !startOnMount" in source

    assert demo_text(demos["count-up-duration"], "en-us") == (
        "Control Animation Duration",
        "Set the duration of the number animation through duration",
    )


def test_count_extensions_render_and_expose_lifecycle_controls(dash_duo):
    app = create_app()
    app.enable_dev_tools(dev_tools_serve_dev_bundles=True)
    dash_duo.start_server(app)

    dash_duo.driver.get(f"{dash_duo.server_url}/components/count-up")
    count_up_control = WebDriverWait(dash_duo.driver, 30).until(lambda driver: driver.find_element("id", "count-up-control"))
    dash_duo.driver.execute_script("arguments[0].scrollIntoView()", count_up_control)
    WebDriverWait(dash_duo.driver, 30).until(lambda driver: (driver.find_element("id", "count-up-control").text or "0") != "0")
    assert dash_duo.get_logs() == []

    dash_duo.driver.get(f"{dash_duo.server_url}/components/countdown")
    WebDriverWait(dash_duo.driver, 30).until(
        lambda driver: driver.find_element("id", "countdown-control").text not in {"", "00:00:00"}
    )
    dash_duo.driver.find_element("id", "countdown-ten-second-trigger").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: "还剩" in driver.find_element("id", "countdown-ten-second-output").text
    )

    dash_duo.driver.find_element("id", "countdown-notice-refresh").click()
    WebDriverWait(dash_duo.driver, 10).until(
        lambda driver: driver.find_element("id", "countdown-notice-button").get_attribute("disabled") is not None
    )
    WebDriverWait(dash_duo.driver, 15).until(
        lambda driver: driver.find_element("id", "countdown-notice-button").get_attribute("disabled") is None
    )

    dash_duo.driver.execute_script("document.getElementById('countdown-pause').click()")
    WebDriverWait(dash_duo.driver, 10).until(lambda driver: "status=paused" in driver.find_element("id", "countdown-output").text)
    assert dash_duo.get_logs() == []
