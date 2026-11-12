"""Use Dash's real clientside Patch builder for stream and file deltas."""

from dash import Dash, html
from src.callbacks.extensions.event_source import STREAM_BATCH_CLIENTSIDE_CALLBACK
from src.callbacks.extensions.socket_io import FILE_CLIENTSIDE_CALLBACK, STREAM_OUTPUT_CLIENTSIDE_CALLBACK


def test_clientside_stream_and_file_patch_operations(dash_duo):
    app = Dash(__name__)
    app.layout = html.Div(id="patch-probe")
    dash_duo.start_server(app)
    dash_duo.wait_for_element("#patch-probe")
    results = dash_duo.driver.execute_script(
        """
        const batch = new Function('return (' + arguments[0] + ')')();
        const stream = new Function('return (' + arguments[1] + ')')();
        const file = new Function('return (' + arguments[2] + ')')();
        const buffer = {transferId: 'one', chunks: {'0': 'A'}};
        return {
            batch: batch([{id: '1', data: 'A'}, {id: '2', data: 'B'}]),
            nextBatch: batch([{id: '3', data: 'C'}]),
            stream: stream({event: 'stream_chunk', data: {index: 2, text: 'B'}}),
            file: file({event: 'file_chunk', data: {transferId: 'one', index: 1, content: 'B'}}, buffer)[0],
            reset: file({event: 'file_chunk', data: {transferId: 'two', index: 0, content: 'C'}}, buffer)[0],
            complete: file({event: 'file_complete'}, {chunks: {'1': 'B', '0': 'A'}})[1],
            buffer
        };
        """,
        STREAM_BATCH_CLIENTSIDE_CALLBACK,
        STREAM_OUTPUT_CLIENTSIDE_CALLBACK,
        FILE_CLIENTSIDE_CALLBACK,
    )
    assert [operation["operation"] for operation in results["batch"]["operations"]] == ["Assign", "Add"]
    assert results["batch"]["operations"][-1]["params"] == {"value": "AB"}
    for name, value in (("nextBatch", "C"), ("stream", "B")):
        assert results[name]["operations"] == [{"operation": "Add", "location": [], "params": {"value": value}}]
    assert results["file"]["operations"] == [{"operation": "Assign", "location": ["chunks", "1"], "params": {"value": "B"}}]
    assert results["reset"] == {"transferId": "two", "chunks": {"0": "C"}}
    assert results["complete"]["content"] == "AB"
    assert results["buffer"] == {"transferId": "one", "chunks": {"0": "A"}}
    assert dash_duo.get_logs() == []
