import dash_antd_components as dac

from ...spec import DemoSpec

VISIBILITY_JS = "function(checked) { return Boolean(checked); }"

# The update is synchronous: runTransition flushes it before taking the new snapshot.
THEME_JS = """async function(clicks, checked, current) {
    if (!clicks) return dash_clientside.no_update;
    const theme = Object.assign({}, current || {});
    const algorithms = Array.isArray(theme.algorithm) ? theme.algorithm : [theme.algorithm || 'default'];
    if (algorithms.includes('dark') === Boolean(checked)) return dash_clientside.no_update;
    theme.algorithm = [checked ? 'dark' : 'default', ...algorithms.filter(x => x !== 'dark' && x !== 'default')];
    await window.dash_antd_components.runTransition('transition-theme', function() {
        dash_clientside.set_props('transition-provider', {theme: theme});
    }, {reverse: Boolean(checked)});
    return dash_clientside.no_update;
}"""

BUTTON_JS = """async function(clicks, current) {
    const theme = Object.assign({}, current || {});
    const algorithms = Array.isArray(theme.algorithm) ? theme.algorithm : [theme.algorithm || 'default'];
    const dark = !algorithms.includes('dark');
    theme.algorithm = [dark ? 'dark' : 'default', ...algorithms.filter(x => x !== 'dark' && x !== 'default')];
    await window.dash_antd_components.runTransition('transition-button', function() {
        dash_clientside.set_props('transition-button-provider', {theme: theme});
    }, {reverse: dark});
    return dash_clientside.no_update;
}"""


def presence():
    return dac.Flex(
        [
            dac.Switch(id="transition-visible", checked=True, style={"alignSelf": "flex-start"}),
            dac.Transition(
                dac.Alert(title="内容在隐藏后保留", type="info"),
                id="transition-presence",
                effect="scale",
                duration=250,
            ),
        ],
        vertical=True,
        gap="middle",
    )


def collapse():
    return dac.Flex(
        [
            dac.Switch(id="transition-expanded", checked=True, style={"alignSelf": "flex-start"}),
            dac.Transition(dac.Input(placeholder="收起后输入内容仍然保留"), id="transition-collapse", mode="collapse"),
        ],
        vertical=True,
        gap="middle",
    )


def theme_switch():
    return dac.ConfigProvider(
        dac.Transition(
            [
                dac.Switch(
                    id="transition-theme-switch",
                    checked=False,
                    checkedChildren=dac.Icon(icon="moon-outlined"),
                    unCheckedChildren=dac.Icon(icon="sun-outlined"),
                ),
                dac.Card(dac.Input(placeholder="主题预览"), style={"marginTop": 16}),
                dac.Fragment(id="transition-theme-state", tokenKeys=["colorBgContainer"]),
            ],
            id="transition-theme",
            mode="view",
            effect="circular",
            duration=450,
        ),
        id="transition-provider",
        theme={"inherit": False, "algorithm": "default", "token": {"colorPrimary": "#1677ff", "fontFamily": "inherit"}},
    )


def theme_button():
    return dac.ConfigProvider(
        dac.Transition(
            [
                dac.Button("切换主题", id="transition-theme-button", icon=dac.Icon(icon="sun-outlined")),
                dac.Card(dac.Input(placeholder="主题预览"), style={"marginTop": 16}),
            ],
            id="transition-button",
            mode="view",
            effect="circular",
            duration=450,
        ),
        id="transition-button-provider",
        theme={"inherit": False, "algorithm": ["default", "compact"], "token": {"fontFamily": "inherit"}},
    )


PRESENCE_CALLBACK = """app.clientside_callback(
    "function(checked) { return Boolean(checked); }",
    Output("transition-presence", "visible"), Input("transition-visible", "checked"),
)"""
COLLAPSE_CALLBACK = """app.clientside_callback(
    "function(checked) { return Boolean(checked); }",
    Output("transition-collapse", "visible"), Input("transition-expanded", "checked"),
)"""
THEME_CALLBACK = """app.clientside_callback(
    THEME_JS, Output("transition-provider", "theme"),
    Input("transition-theme-switch", "n_clicks"),
    State("transition-theme-switch", "clickedChecked"), State("transition-provider", "theme"),
    prevent_initial_call=True,
)
app.clientside_callback(
    "function(theme) { return theme === 'dark'; }",
    Output("transition-theme-switch", "checked"), Input("transition-theme-state", "theme"),
    prevent_initial_call=True,
)"""
BUTTON_CALLBACK = """app.clientside_callback(
    BUTTON_JS, Output("transition-button-provider", "theme"),
    Input("transition-theme-button", "n_clicks"), State("transition-button-provider", "theme"),
    prevent_initial_call=True,
)"""

DEMOS = (
    DemoSpec(
        "transition-presence",
        "transition",
        "进入与退出",
        "缩放过渡保留子组件状态。",
        presence,
        python_callback=PRESENCE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "transition-collapse",
        "transition",
        "展开与收起",
        "高度动画结束后恢复自然布局。",
        collapse,
        python_callback=COLLAPSE_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "transition-theme",
        "transition",
        "开关切换主题",
        "使用现有 Switch、Fragment 和 ConfigProvider，动画不管理主题。",
        theme_switch,
        python_callback=THEME_CALLBACK,
        python_callback_dependencies=("THEME_JS",),
        source="dash",
    ),
    DemoSpec(
        "transition-button",
        "transition",
        "按钮切换主题",
        "触发控件可以自由替换，保留紧凑算法和主题配置。",
        theme_button,
        python_callback=BUTTON_CALLBACK,
        python_callback_dependencies=("BUTTON_JS",),
        source="dash",
    ),
)
