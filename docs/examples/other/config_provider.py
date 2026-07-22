from dash import Input, Output, html

import dash_antd_components as dac

from ..spec import DemoSpec


def theme_token():
    token_options = [
        "colorPrimary",
        "colorBgContainer",
        "colorText",
        "colorBorder",
        "borderRadius",
    ]
    default_token_keys = ["colorPrimary", "colorBgContainer", "colorText", "borderRadius"]
    return html.Div(
        [
            dac.Select(
                id="config-provider-theme-token-keys",
                options=[{"label": key, "value": key} for key in token_options],
                value=default_token_keys,
                mode="multiple",
                allowClear=True,
                style={"width": "100%"},
            ),
            dac.ThemeToken(
                id="config-provider-theme-token-state",
                tokenKeys=default_token_keys,
            ),
            html.Pre(
                "{}",
                id="config-provider-theme-token-output",
                className=(
                    "m-0 min-h-36 overflow-auto whitespace-pre-wrap rounded-md bg-slate-50 p-4 "
                    "text-sm dark:bg-[#1f1f1f]"
                ),
            ),
        ],
        className="flex flex-col gap-4",
    )


DEMOS = (
    DemoSpec(
        "config-provider-theme-token",
        "config-provider",
        "读取主题 Token",
        "通过 tokenKeys 仅向 Dash 回传需要的 Design Token，并监听当前主题变化。",
        theme_token,
        python_callback="""
@app.callback(
    Output("config-provider-theme-token-state", "tokenKeys"),
    Input("config-provider-theme-token-keys", "value"),
)
def select_theme_tokens(token_keys):
    return token_keys or []


@app.callback(
    Output("config-provider-theme-token-output", "children"),
    Input("config-provider-theme-token-state", "token"),
)
def show_theme_tokens(token):
    token = token or {}
    return "\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
""",
        source="dash",
    ),
)


def register_callbacks(app):
    @app.callback(
        Output("config-provider-theme-token-state", "tokenKeys"),
        Input("config-provider-theme-token-keys", "value"),
    )
    def select_theme_tokens(token_keys):
        return token_keys or []

    @app.callback(
        Output("config-provider-theme-token-output", "children"),
        Input("config-provider-theme-token-state", "token"),
    )
    def show_theme_tokens(token):
        token = token or {}
        return "\n".join(f"{key}: {token[key]}" for key in sorted(token)) or "{}"
