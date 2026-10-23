import json

from dash import Dash, Input, Output, html
from flask import Response, request
from selenium.webdriver.support.ui import WebDriverWait

import dash_antd_components as dac


def test_event_source_reconnect_resumes_and_preserves_text(dash_duo):
    app = Dash(__name__)
    cursors = []

    @app.server.route("/resumable-events")
    def events():
        cursor = request.headers.get("Last-Event-ID", "")
        cursors.append(cursor)
        if cursor == "2":
            return Response(status=204)
        index = 2 if cursor == "1" else 1
        return Response(f"id: {index}\ndata: {'B' if index == 2 else 'A'}\n\n", mimetype="text/event-stream")

    app.layout = html.Div(
        [
            dac.EventSource(
                id="stream",
                url="/resumable-events",
                autoReconnect=True,
                reconnectDelay=50,
                reconnectMaxDelay=50,
                messageThrottle=20,
            ),
            html.Pre(id="state"),
        ]
    )

    @app.callback(
        Output("state", "children"),
        Input("stream", "streamData"),
        Input("stream", "lastEventId"),
        Input("stream", "status"),
    )
    def display(text, cursor, status):
        return json.dumps([text, cursor, status])

    dash_duo.start_server(app)
    dash_duo.wait_for_text_to_equal("#state", '["AB", "2", "DISCONNECTED"]')
    assert cursors == ["", "1", "2"]
    assert not dash_duo.get_logs()


def test_event_source_batches_and_live_publication_changes(dash_duo):
    app = Dash(__name__)

    @app.server.route("/batch-events")
    def events():
        return Response(
            "id: 1\ndata: ab\n\nevent: ping\ndata:\n\nevent: ignored\ndata: NO\n\nid: 2\ndata: cd\n\n",
            mimetype="text/event-stream",
        )

    app.layout = html.Div(
        [
            dac.EventSource(
                id="stream",
                url="/batch-events",
                headers={"X-Test": "batch"},
                events=["message", "ping"],
                immediate=False,
                messageThrottle=100,
                streamDataMaxLength=3,
            ),
            html.Button("Start", id="start"),
            html.Pre(id="state"),
        ]
    )

    app.clientside_callback(
        "function(n) {return n ? 'open' : window.dash_clientside.no_update;}",
        Output("stream", "operation"),
        Input("start", "n_clicks"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("state", "children"),
        Input("stream", "messages"),
        Input("stream", "streamData"),
    )
    def display(messages, text):
        return json.dumps({"events": [[m["event"], m["data"], m["id"]] for m in messages or []], "text": text})

    dash_duo.start_server(app)
    dash_duo.find_element("#start").click()
    dash_duo.wait_for_contains_text("#state", '"text": "bcd"')
    state = json.loads(dash_duo.find_element("#state").text)
    assert state["events"] == [["message", "ab", "1"], ["ping", "", "1"], ["message", "cd", "2"]]
    dash_duo.driver.execute_script("window.dash_clientside.set_props('stream', {streamDataEnabled: false});")
    WebDriverWait(dash_duo.driver, 5).until(lambda driver: json.loads(driver.find_element("id", "state").text)["text"] == "")
    assert not dash_duo.get_logs()
