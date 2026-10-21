"""VideoPlayer demo callbacks."""

import json

from dash import Input, Output, State, ctx, no_update

from ...layouts.extensions.video_player.layout import video_sources


def register_callbacks(app):
    @app.callback(Output("video-player-source-target", "source"), Input("video-player-source-type", "value"))
    def choose_video_source(kind):
        return video_sources()[kind]

    @app.callback(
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
