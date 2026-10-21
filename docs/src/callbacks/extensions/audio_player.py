"""AudioPlayer demo callbacks."""

import json

from dash import Input, Output, State, ctx, no_update


def register_callbacks(app):
    @app.callback(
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
