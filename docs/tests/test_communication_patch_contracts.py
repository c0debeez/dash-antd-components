"""Communication demos append deltas while keeping resets and retention bounds."""

import pytest
from dash import Dash, Patch, no_update
from src.callbacks.extensions.socket_io import register_callbacks
from src.layouts.extensions.event_source import layout as event_source_layout


@pytest.mark.parametrize("length", [0, 19, 20, 24])
@pytest.mark.parametrize("room", [False, True])
def test_message_logs_patch_only_new_items_and_expired_entries(length, room):
    app = Dash(__name__)
    register_callbacks(app)
    name = "append_room_message" if room else "append_chat_message"
    callback = next(
        value["callback"].__wrapped__
        for value in app.callback_map.values()
        if value.get("callback") and value["callback"].__wrapped__.__name__ == name
    )
    message = {"event": "room_message" if room else "chat_message", "data": {"sender": "Alice", "text": "hello", "room": "one"}}
    args = ([], {"locale": "en-us"}) if room else ()
    patch = callback(message, ["old"] * length, *args)
    assert isinstance(patch, Patch)
    operations = patch.to_plotly_json()["operations"]
    assert [operation["operation"] for operation in operations] == ["Delete"] * max(0, length - 19) + ["Append"]
    assert all(operation["location"] == [0] for operation in operations[:-1])
    assert operations[-1]["location"] == []
    assert callback({"event": "ignored"}, [], *args) is no_update


def test_sse_examples_consume_ordered_batches_without_accumulated_snapshots():
    for factory in (event_source_layout.get_stream, event_source_layout.post_stream):
        source = factory().to_plotly_json()["props"]["children"][2].to_plotly_json()["props"]
        assert source["streamDataEnabled"] is False
        assert source["messageThrottle"] > 0
    for demo in event_source_layout.DEMOS[1:]:
        assert "dash_clientside.Patch()" in demo.python_source
        assert '"messages"' in demo.python_source
        assert "id:" in demo.python_source
