"""Streaming demos use the shared demo frame without decorative inner panels."""

import pytest
from src.layouts.extensions.event_source import layout as event_source_layout
from src.layouts.extensions.socket_io import layout as socket_io_layout


@pytest.mark.parametrize(
    "factory",
    [
        event_source_layout.native_stream,
        event_source_layout.get_stream,
        event_source_layout.post_stream,
        socket_io_layout.streaming,
    ],
)
def test_stream_controls_and_output_use_standard_demo_layout(factory):
    props = factory().to_plotly_json()["props"]
    assert props["vertical"] is True
    assert props["gap"] == "medium"
    controls = props["children"][1].to_plotly_json()["props"]
    assert controls["wrap"] is True
    assert "style" not in controls
    output = props["children"][-1].to_plotly_json()["props"]
    assert output["style"] == {
        "minHeight": 168,
        "maxHeight": 320,
        "marginBottom": 0,
        "whiteSpace": "pre-wrap",
        "overflowY": "auto",
    }


def test_stream_example_source_has_no_decorative_panel_styles():
    demos = (*event_source_layout.DEMOS, *socket_io_layout.DEMOS)
    for demo in demos:
        assert "STREAM_CONTROLS_STYLE" not in demo.python_source
        assert "linear-gradient" not in demo.python_source
        assert "boxShadow" not in demo.python_source
