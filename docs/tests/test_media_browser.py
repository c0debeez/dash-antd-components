"""Exercise upgraded media dependencies against Dash's selected React runtime."""

import json
import os
from pathlib import Path

import pytest
from dash import Dash, Input, Output, html
from flask import send_from_directory
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac

MEDIA_ROOT = Path(__file__).resolve().parents[1] / "src/assets/media"


@pytest.mark.parametrize("kind", ["audio", "video"])
def test_media_controls_commands_and_events_use_host_react(dash_duo, kind):
    app = Dash(__name__)

    @app.server.get("/test-media/<filename>")
    def media_file(filename):
        return send_from_directory(MEDIA_ROOT, filename)

    player = (
        dac.AudioPlayer(
            id="player",
            playlist=[
                {"id": "first", "src": "/test-media/viper.mp3", "title": "First track"},
                {"id": "second", "src": "/test-media/t-rex-roar.mp3", "title": "Second track"},
            ],
        )
        if kind == "audio"
        else dac.VideoPlayer(id="player", source={"type": "mp4", "src": "/test-media/flower.mp4"})
    )
    app.layout = dac.ConfigProvider(
        [player, html.Pre(id="media-state")],
        locale="en_US",
    )

    @app.callback(
        Output("media-state", "children"),
        Input("player", "eventData"),
        Input("player", "commandResult"),
    )
    def show_state(event, result):
        return json.dumps({"event": event, "result": result})

    dash_duo.start_server(app)
    wait = WebDriverWait(dash_duo.driver, 20)
    wait.until(lambda driver: driver.execute_script("return window.React.version") == os.environ["REACT_VERSION"])
    wait.until(
        lambda driver: driver.execute_script(
            "const media = document.querySelector('#player audio, #player video'); return media && media.readyState >= 1;"
        )
    )

    def command(seq, action, value=None):
        payload = {"seq": seq, "action": action}
        if value is not None:
            payload["value"] = value
        dash_duo.driver.execute_script("window.dash_clientside.set_props('player', {command: arguments[0]});", payload)
        wait.until(lambda driver: json.loads(driver.find_element("id", "media-state").text)["result"] == {"seq": seq, "ok": True})

    command(1, "setVolume", 0.35)
    assert dash_duo.driver.execute_script("return document.querySelector('#player audio, #player video').volume") == 0.35

    play_button = dash_duo.wait_for_element("#player button[aria-label='Play']", timeout=10)
    play_button.click()
    wait.until(lambda driver: driver.execute_script("return !document.querySelector('#player audio, #player video').paused"))
    dash_duo.wait_for_contains_text("#media-state", '"name": "play"')
    command(2, "pause")
    wait.until(lambda driver: driver.execute_script("return document.querySelector('#player audio, #player video').paused"))
    dash_duo.wait_for_contains_text("#media-state", '"name": "pause"')

    if kind == "audio":
        command(3, "selectTrack", "second")
        wait.until(
            lambda driver: driver.execute_script("return document.querySelector('#player audio').currentSrc").endswith(
                "/test-media/t-rex-roar.mp3"
            )
        )
        dash_duo.wait_for_contains_text("#media-state", '"trackId": "second"')

    assert not dash_duo.get_logs()
