"""Start owns button state until the stream finishes, including cancellation."""

import asyncio
import socket
import threading
import time

import uvicorn
from selenium.webdriver.support.ui import WebDriverWait
from src.api.views import socketio as socketio_api

from src import create_app


def test_repeated_stream_start_stop_keeps_controls_in_sync(dash_duo, monkeypatch):
    stream_text = socketio_api.stream_text

    async def delayed_cleanup(*args, **kwargs):
        await stream_text(*args, **kwargs)
        # Keep the generating callback alive after the cancellation request returns.
        await asyncio.sleep(0.3)

    monkeypatch.setattr(socketio_api, "stream_text", delayed_cleanup)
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
        for _ in range(6):
            WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
            start.click()
            WebDriverWait(driver, 10).until(lambda _: stop.is_enabled() and not start.is_enabled())
            WebDriverWait(driver, 10).until(lambda _: bool(getattr(app.state, "socketio_stream_cancellations", {})))
            stop.click()
            WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
            assert not app.state.socketio_stream_cancellations
            assert not stop.is_enabled()
        # Normal completion must restore the same idle state as cancellation.
        start.click()
        WebDriverWait(driver, 10).until(lambda _: not start.is_enabled())
        WebDriverWait(driver, 10).until(lambda _: start.is_enabled())
        assert not stop.is_enabled()
        assert not app.state.socketio_stream_cancellations
        assert dash_duo.get_logs() == []
    finally:
        driver.get("about:blank")
        server.should_exit = True
        thread.join(timeout=15)
        listener.close()
        assert not thread.is_alive()
