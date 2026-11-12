"""Start owns button state until the stream finishes, including cancellation."""

import asyncio
import socket
import threading
import time
from unittest.mock import AsyncMock

import uvicorn
from selenium.webdriver.support.ui import WebDriverWait
from src.api.views import socketio as socketio_api
from src.utils.api import API

from src import create_app


def test_repeated_stream_start_stop_keeps_controls_in_sync(dash_duo, monkeypatch):
    stream_text = socketio_api.stream_text
    completed = []

    async def delayed_cleanup(*args, **kwargs):
        await stream_text(*args, **kwargs)
        completed.append((args[3].is_set(), time.monotonic()))
        # Keep the generating callback alive after the cancellation request returns.
        await asyncio.sleep(0.3)

    monkeypatch.setattr(socketio_api, "stream_text", delayed_cleanup)
    http_cancel = AsyncMock(side_effect=AssertionError("Stop must use the existing Socket.IO connection"))
    monkeypatch.setattr(API, "cancel_socket_task", http_cancel)
    app = create_app({"TESTING": True})
    listener = socket.socket()
    listener.bind(("127.0.0.1", 0))
    listener.listen()
    port = listener.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(app.state.asgi, log_config=None, access_log=False))
    thread = threading.Thread(target=server.run, kwargs={"sockets": [listener]}, daemon=True)
    thread.start()
    driver = dash_duo.driver
    try:
        deadline = time.monotonic() + 10
        while not server.started and thread.is_alive() and time.monotonic() < deadline:
            time.sleep(0.01)
        assert server.started
        driver.get(f"http://127.0.0.1:{port}/components/socket-io")
        dash_duo.wait_for_element("#socket-io-stream-start", timeout=30)
        WebDriverWait(driver, 15).until(lambda _: len(app.state.socketio.manager.rooms.get("/", {}).get(None, {})) == 5)
        start = dash_duo.find_element("#socket-io-stream-start")
        stop = dash_duo.find_element("#socket-io-stream-stop")
        assert stop.is_enabled() is False
        change_theme = "dash_clientside.set_props('preferences', {data: {theme: arguments[0], locale: 'zh-cn'}});"
        for mode, color in (("light", "rgb(140, 149, 159)"), ("dark", "rgb(72, 79, 88)")):
            driver.execute_script(change_theme, mode)
            WebDriverWait(driver, 10).until(
                lambda browser, mode=mode: browser.execute_script(
                    "return document.documentElement.classList.contains(arguments[0])", mode
                )
            )
            assert (
                driver.execute_script("""
                return ['#socket-io-chat-output', '#socket-io-room-output', '#socket-io-stream-output', '#document-scrollbar']
                    .map(selector => {
                        const style = getComputedStyle(document.querySelector(selector));
                        return [style.scrollbarColor, style.scrollbarWidth];
                    });
            """)
                == [[f"{color} rgba(0, 0, 0, 0)", "thin"]] * 4
            )
            assert (
                driver.execute_script("""
                return getComputedStyle(document.getElementById('content-scroll')).scrollbarWidth;
            """)
                == "none"
            )
        driver.execute_script("""
            const stop = document.getElementById('socket-io-stream-stop');
            stop.addEventListener('click', () => {
                window.stopClickedAt = performance.now();
                window.stopFeedbackDelay = null;
            });
            new MutationObserver(() => {
                if (stop.classList.contains('ant-btn-loading') && window.stopFeedbackDelay === null) {
                    window.stopFeedbackDelay = performance.now() - window.stopClickedAt;
                }
            }).observe(stop, {attributes: true, attributeFilter: ['class']});
        """)
        for _ in range(6):
            WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
            start.click()
            WebDriverWait(driver, 10).until(lambda _: stop.is_enabled() and not start.is_enabled())
            WebDriverWait(driver, 10).until(lambda _: bool(getattr(app.state, "socketio_stream_cancellations", {})))
            clicked_at = time.monotonic()
            stop.click()
            WebDriverWait(driver, 2).until(lambda browser: browser.execute_script("return window.stopFeedbackDelay !== null"))
            assert driver.execute_script("return window.stopFeedbackDelay") < 250
            WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
            assert not app.state.socketio_stream_cancellations
            assert not stop.is_enabled()
            assert completed[-1][0] is True
            assert completed[-1][1] - clicked_at < 0.5
        # Normal completion must restore the same idle state as cancellation.
        start.click()
        WebDriverWait(driver, 10).until(lambda _: not start.is_enabled())
        WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
        assert not stop.is_enabled()
        assert not app.state.socketio_stream_cancellations
        http_cancel.assert_not_awaited()
        assert dash_duo.get_logs() == []
    finally:
        driver.get("about:blank")
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
