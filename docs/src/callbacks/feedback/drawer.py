"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State, ctx

import dash_antd_components as dac

from ...utils.i18n import normalize_locale


def content():
    return dac.Flex(
        [
            dac.Paragraph("这是抽屉中的内容。"),
            dac.Paragraph("用户无需离开当前页面即可完成临时任务。"),
            dac.Paragraph("关闭抽屉后可以平滑地回到原任务。"),
        ],
        vertical=True,
        gap="small",
    )


def open_button(button_id, text="打开抽屉"):
    return dac.Button(text, id=button_id, type="primary")


def loading():
    return dac.Flex(
        [
            dac.Switch(
                id="drawer-loading-control",
                checked=True,
                checkedChildren="加载中",
                unCheckedChildren="显示内容",
            ),
            open_button("drawer-loading-open"),
            dac.Drawer(
                content(),
                id="drawer-loading",
                title="加载中的抽屉",
                open=False,
                loading=True,
                destroyOnHidden=True,
            ),
        ],
        vertical=True,
        gap="medium",
        align="start",
    )


OPEN_JS = """
function (nClicks) {
    return nClicks ? true : dash_clientside.no_update;
}
"""


def register_callbacks(app):
    open_pairs = [
        ("drawer-basic-open", "drawer-basic"),
        ("drawer-placement-open", "drawer-placement"),
        ("drawer-resizable-open", "drawer-resizable"),
        ("drawer-loading-open", "drawer-loading"),
        ("drawer-current-open", "drawer-current"),
        ("drawer-profile-open", "drawer-profile"),
        ("drawer-parent-open", "drawer-parent"),
        ("drawer-child-open", "drawer-child"),
        ("drawer-size-open", "drawer-size"),
        ("drawer-mask-blur-open", "drawer-mask-blur"),
        ("drawer-mask-dimmed-open", "drawer-mask-dimmed"),
        ("drawer-mask-none-open", "drawer-mask-none"),
        ("drawer-closable-open", "drawer-closable"),
        ("drawer-style-open", "drawer-style"),
        ("drawer-style-fn-open", "drawer-style-fn"),
        ("drawer-state-open", "drawer-state"),
    ]
    for button_id, drawer_id in open_pairs:
        app.clientside_callback(
            OPEN_JS,
            Output(drawer_id, "open"),
            Input(button_id, "n_clicks"),
            prevent_initial_call=True,
        )

    @app.callback(Output("drawer-placement", "placement"), Input("drawer-placement-control", "value"))
    def update_drawer_placement(value):
        return value

    @app.callback(Output("drawer-resizable", "placement"), Input("drawer-resizable-placement", "value"))
    def update_resizable_drawer_placement(value):
        return value

    @app.callback(
        Output("drawer-resizable-output", "code"),
        Output("drawer-resizable-inner", "code"),
        inputs={
            "size": Input("drawer-resizable", "drawerSize"),
            "starts": Input("drawer-resizable", "n_resize_start"),
            "ends": Input("drawer-resizable", "n_resize_end"),
            "locale": State("locale", "data"),
        },
    )
    def show_resize_state(size, starts, ends, locale):
        text = f"drawerSize={size!r}\nn_resize_start={starts}\nn_resize_end={ends}"
        status = f"Current size: {size!r}" if normalize_locale(locale) == "en-us" else f"当前尺寸：{size!r}"
        return text, status

    @app.callback(Output("drawer-loading", "loading"), Input("drawer-loading-control", "checked"))
    def update_drawer_loading(loading):
        return loading

    @app.callback(
        Output("drawer-extra", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-extra-open", "n_clicks"),
            "_cancel": Input("drawer-extra-cancel", "n_clicks"),
            "_ok": Input("drawer-extra-ok", "n_clicks"),
        },
    )
    def control_extra_drawer(_open, _cancel, _ok):
        return ctx.triggered_id == "drawer-extra-open"

    @app.callback(
        Output("drawer-form", "open"),
        prevent_initial_call=True,
        inputs={
            "_open": Input("drawer-form-open", "n_clicks"),
            "_cancel": Input("drawer-form-cancel", "n_clicks"),
            "_submit": Input("drawer-form-submit", "n_clicks"),
        },
    )
    def control_form_drawer(_open, _cancel, _submit):
        return ctx.triggered_id == "drawer-form-open"

    @app.callback(Output("drawer-size", "size"), Input("drawer-size-control", "value"))
    def update_drawer_size(value):
        return value

    @app.callback(
        Output("drawer-state-output", "code"),
        inputs={
            "opened": Input("drawer-state", "open"),
            "closes": Input("drawer-state", "n_close"),
            "size": Input("drawer-state", "drawerSize"),
            "ends": Input("drawer-state", "n_resize_end"),
        },
    )
    def show_drawer_state(opened, closes, size, ends):
        return f"open={opened!r}\nn_close={closes}\ndrawerSize={size!r}\nn_resize_end={ends}"
