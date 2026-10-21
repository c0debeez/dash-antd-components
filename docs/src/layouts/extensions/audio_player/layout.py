"""AudioPlayer demos."""

from dash import get_asset_url

import dash_antd_components as dac

from ...spec import DemoSpec


def audio_tracks() -> list[dac.AudioPlayer.Playlist]:
    return [
        {"id": "viper", "title": "Viper", "src": get_asset_url("media/viper.mp3")},
        {"id": "t-rex", "title": "T-Rex Roar", "src": get_asset_url("media/t-rex-roar.mp3")},
    ]


def playlist():
    return dac.AudioPlayer(playlist=audio_tracks())


def commands():
    return dac.Flex(
        [
            dac.AudioPlayer(
                id="audio-player-command-target",
                playlist=audio_tracks(),
                events={"play": True, "pause": True, "ended": True, "trackchange": True, "timeupdate": {"throttle": 1000}},
            ),
            dac.Space(
                [
                    dac.Button("播放", id="audio-player-play", type="primary"),
                    dac.Button("暂停", id="audio-player-pause"),
                    dac.Button("下一曲", id="audio-player-next"),
                    dac.Button("跳到 10 秒", id="audio-player-seek"),
                ],
                wrap=True,
            ),
            dac.Highlight(id="audio-player-event", language="json", code="{}"),
        ],
        vertical=True,
        gap="middle",
    )


COMMAND_CALLBACK = '''@app.callback(
    Output("audio-player-command-target", "command"),
    Input("audio-player-play", "n_clicks"),
    Input("audio-player-pause", "n_clicks"),
    Input("audio-player-next", "n_clicks"),
    Input("audio-player-seek", "n_clicks"),
    State("audio-player-command-target", "command"),
    prevent_initial_call=True,
)
def control_audio(_, __, ___, ____, previous):
    commands = {
        "audio-player-play": ("play", None),
        "audio-player-pause": ("pause", None),
        "audio-player-next": ("next", None),
        "audio-player-seek": ("seek", 10),
    }
    triggered_id = ctx.triggered_id
    if not isinstance(triggered_id, str) or triggered_id not in commands:
        return no_update
    action, value = commands[triggered_id]
    return {"seq": (previous or {}).get("seq", 0) + 1, "action": action, "value": value}


@app.callback(
    Output("audio-player-event", "code"),
    Input("audio-player-command-target", "eventData"),
    Input("audio-player-command-target", "commandResult"),
)
def show_audio_event(event, result):
    return json.dumps({"event": event, "commandResult": result}, ensure_ascii=False, indent=2)
'''


DEMOS = (
    DemoSpec(
        "audio-player-playlist",
        "audio-player",
        "播放列表",
        "曲目切换在浏览器内完成，Dash 只接收已订阅的事件。",
        playlist,
    ),
    DemoSpec(
        "audio-player-command",
        "audio-player",
        "命令与事件",
        "递增 seq 只执行一次命令；进度事件至少间隔 500 毫秒。",
        commands,
        python_preamble="import json\nfrom dash import Input, Output, State, ctx, no_update",
        python_callback=COMMAND_CALLBACK,
        source="dash",
    ),
)
