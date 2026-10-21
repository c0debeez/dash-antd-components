"""VideoPlayer demos."""

from dash import get_asset_url

import dash_antd_components as dac

from ...spec import DemoSpec


def video_sources() -> dict[str, dac.VideoPlayer.Source]:
    return {
        "mp4": {"type": "mp4", "src": get_asset_url("media/flower.mp4")},
        "hls": {"type": "hls", "src": "https://test-streams.mux.dev/x36xhzz/x36xhzz.m3u8"},
        "dash": {"type": "dash", "src": "https://dash.akamaized.net/akamai/bbb_30fps/bbb_30fps.mpd"},
    }


def sources():
    return dac.Flex(
        [
            dac.Segmented(
                id="video-player-source-type",
                options=[{"label": "MP4", "value": "mp4"}, {"label": "HLS", "value": "hls"}, {"label": "DASH", "value": "dash"}],
                value="mp4",
                style={"width": "fit-content"},
            ),
            dac.VideoPlayer(id="video-player-source-target", source=video_sources()["mp4"]),
        ],
        vertical=True,
        gap="middle",
    )


def commands():
    return dac.Flex(
        [
            dac.VideoPlayer(
                id="video-player-command-target",
                source=video_sources()["mp4"],
                events={"play": True, "pause": True, "ended": True, "error": True, "timeupdate": {"throttle": 1000}},
            ),
            dac.Space(
                [
                    dac.Button("播放", id="video-player-play", type="primary"),
                    dac.Button("暂停", id="video-player-pause"),
                    dac.Button("跳到 3 秒", id="video-player-seek"),
                ],
                wrap=True,
            ),
            dac.Highlight(id="video-player-event", language="json", code="{}"),
        ],
        vertical=True,
        gap="middle",
    )


SOURCE_CALLBACK = '''@app.callback(
    Output("video-player-source-target", "source"),
    Input("video-player-source-type", "value"),
)
def choose_video_source(kind):
    return video_sources()[kind]
'''

COMMAND_CALLBACK = '''@app.callback(
    Output("video-player-command-target", "command"),
    Input("video-player-play", "n_clicks"),
    Input("video-player-pause", "n_clicks"),
    Input("video-player-seek", "n_clicks"),
    State("video-player-command-target", "command"),
    prevent_initial_call=True,
)
def control_video(_, __, ___, previous):
    commands = {
        "video-player-play": ("play", None),
        "video-player-pause": ("pause", None),
        "video-player-seek": ("seek", 3),
    }
    triggered_id = ctx.triggered_id
    if not isinstance(triggered_id, str) or triggered_id not in commands:
        return no_update
    action, value = commands[triggered_id]
    return {"seq": (previous or {}).get("seq", 0) + 1, "action": action, "value": value}


@app.callback(
    Output("video-player-event", "code"),
    Input("video-player-command-target", "eventData"),
    Input("video-player-command-target", "commandResult"),
)
def show_video_event(event, result):
    return json.dumps({"event": event, "commandResult": result}, ensure_ascii=False, indent=2)
'''


DEMOS = (
    DemoSpec(
        "video-player-sources",
        "video-player",
        "媒体源",
        "MP4、HLS 和 DASH 按源类型加载对应引擎。",
        sources,
        python_callback=SOURCE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "video-player-command",
        "video-player",
        "命令与事件",
        "播放控制在浏览器内完成；只有订阅的事件和命令回执返回 Dash。",
        commands,
        python_preamble="import json\nfrom dash import Input, Output, State, ctx, no_update",
        python_callback=COMMAND_CALLBACK,
        source="dash",
    ),
)
