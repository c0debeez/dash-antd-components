import json

from dash import Input, Output


def register_callbacks(app):
    @app.callback(Output("captcha-form-output", "code"), Input("captcha-form", "values"))
    def show_confirmation(values):
        return json.dumps(values, ensure_ascii=False, indent=2)
