from dash import Input, Output, State, html

import dash_antd_components as dac

from ...spec import DemoSpec


def presence():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="transition-effect",
                value="fade",
                options=[
                    {"label": "淡入淡出", "value": "fade"},
                    {"label": "滑动", "value": "slide"},
                    {"label": "缩放", "value": "scale"},
                ],
            ),
            dac.Switch(id="transition-visible", checked=True, style={"alignSelf": "flex-start"}),
            html.Div(
                dac.Transition(dac.Alert(title="消息已准备就绪", type="info"), id="transition-presence", duration=300),
                style={"minHeight": 64},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def collapse():
    return dac.Flex(
        [
            dac.Button("高级筛选", id="transition-filter-toggle", icon=dac.Icon(icon="filter-outlined")),
            dac.Transition(
                dac.Flex(
                    [
                        dac.Input(id="transition-filter-keyword", placeholder="关键词"),
                        dac.Select(
                            placeholder="任务状态",
                            options=[{"label": "进行中", "value": "active"}, {"label": "已完成", "value": "done"}],
                            style={"width": "100%"},
                        ),
                    ],
                    vertical=True,
                    gap="middle",
                ),
                id="transition-collapse",
                mode="collapse",
            ),
        ],
        vertical=True,
        gap="middle",
    )


def retention():
    field_style = {
        "width": "100%",
        "minHeight": 64,
        "boxSizing": "border-box",
        "padding": 8,
        "border": "1px solid var(--ant-color-border, #d9d9d9)",
        "borderRadius": 6,
        "background": "transparent",
        "color": "inherit",
        "font": "inherit",
    }
    return dac.Flex(
        [
            dac.Switch(id="transition-retain-visible", checked=True, style={"alignSelf": "flex-start"}),
            dac.Text("保留内容"),
            html.Div(
                dac.Transition(
                    html.Textarea(id="transition-kept-input", placeholder="输入草稿后隐藏再显示", style=field_style),
                    id="transition-kept",
                ),
                style={"minHeight": 40},
            ),
            dac.Text("退出后销毁"),
            html.Div(
                dac.Transition(
                    html.Textarea(id="transition-removed-input", placeholder="重新显示时创建空输入框", style=field_style),
                    id="transition-removed",
                    unmountOnExit=True,
                ),
                style={"minHeight": 40},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def content_switch():
    return dac.Transition(
        dac.Flex(
            [
                dac.RadioGroup(
                    id="transition-content-mode",
                    value="summary",
                    options=[{"label": "摘要", "value": "summary"}, {"label": "详情", "value": "detail"}],
                ),
                dac.Title("发布文档", level=5),
                dac.Text("进行中"),
                html.Div(dac.Text("整理组件示例并完成测试。"), id="transition-task-detail", hidden=True),
            ],
            vertical=True,
            gap="middle",
            style={"minHeight": 160},
        ),
        id="transition-content",
        mode="view",
        effect="fade",
        duration=300,
    )


def theme_switch():
    return dac.ConfigProvider(
        dac.Transition(
            [
                dac.Flex(
                    [
                        dac.Switch(
                            id="transition-theme-switch",
                            checked=False,
                            checkedChildren=dac.Icon(icon="moon-outlined"),
                            unCheckedChildren=dac.Icon(icon="sun-outlined"),
                        ),
                        dac.Button("切换主题", id="transition-theme-button", icon=dac.Icon(icon="sun-outlined")),
                    ],
                    gap="middle",
                    align="center",
                    wrap=True,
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
        theme={"inherit": False, "algorithm": "default", "token": {"fontFamily": "inherit"}},
    )


def configuration():
    return dac.Flex(
        [
            dac.Text("动画时长（毫秒）"),
            dac.Slider(id="transition-duration", min=0, max=1500, step=50, value=500),
            dac.Select(
                id="transition-easing",
                value="ease-in-out",
                options=[
                    {"label": "Linear", "value": "linear"},
                    {"label": "Ease In", "value": "ease-in"},
                    {"label": "Ease Out", "value": "ease-out"},
                    {"label": "Ease In Out", "value": "ease-in-out"},
                ],
                style={"width": "100%"},
            ),
            dac.Button("显示 / 隐藏", id="transition-play"),
            html.Div(
                dac.Transition(
                    dac.Alert(title="动画预览", type="success"), id="transition-configured", effect="slide", duration=500
                ),
                style={"minHeight": 64},
            ),
            dac.Highlight(id="transition-lifecycle", language="json", code="{}"),
        ],
        vertical=True,
        gap="middle",
    )


def register_presence(app):
    app.clientside_callback(
        "function(show, effect) { return [Boolean(show), effect]; }",
        Output("transition-presence", "visible"),
        Output("transition-presence", "effect"),
        Input("transition-visible", "checked"),
        Input("transition-effect", "value"),
    )


def register_collapse(app):
    app.clientside_callback(
        "function(clicks) { return !(clicks % 2); }",
        Output("transition-collapse", "visible"),
        Input("transition-filter-toggle", "n_clicks"),
    )


def register_retention(app):
    app.clientside_callback(
        "function(show) { return [Boolean(show), Boolean(show)]; }",
        Output("transition-kept", "visible"),
        Output("transition-removed", "visible"),
        Input("transition-retain-visible", "checked"),
    )


def register_content(app):
    app.clientside_callback(
        """async function(mode) {
        await window.dash_antd_components.runTransition('transition-content', function() {
            dash_clientside.set_props('transition-task-detail', {hidden: mode !== 'detail'});
        });
        return dash_clientside.no_update;
    }""",
        Output("transition-task-detail", "hidden"),
        Input("transition-content-mode", "value"),
        prevent_initial_call=True,
    )


def register_theme(app):
    app.clientside_callback(
        """async function(switchClicks, buttonClicks, checked, current) {
        const trigger = dash_clientside.callback_context.triggered_id;
        const theme = Object.assign({}, current || {});
        const algorithms = Array.isArray(theme.algorithm) ? theme.algorithm : [theme.algorithm || 'default'];
        const dark = trigger === 'transition-theme-button' ? !algorithms.includes('dark') : Boolean(checked);
        if (dark === algorithms.includes('dark')) return dash_clientside.no_update;
        theme.algorithm = [dark ? 'dark' : 'default', ...algorithms.filter(x => x !== 'dark' && x !== 'default')];
        await window.dash_antd_components.runTransition('transition-theme', function() {
            dash_clientside.set_props('transition-provider', {theme});
        }, {reverse: dark});
        return dash_clientside.no_update;
    }""",
        Output("transition-provider", "theme"),
        Input("transition-theme-switch", "n_clicks"),
        Input("transition-theme-button", "n_clicks"),
        State("transition-theme-switch", "clickedChecked"),
        State("transition-provider", "theme"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        "function(theme) { return theme === 'dark'; }",
        Output("transition-theme-switch", "checked"),
        Input("transition-theme-state", "theme"),
    )


def register_configuration(app):
    app.clientside_callback(
        "function(clicks, duration, easing) { return [!(clicks % 2), duration, easing]; }",
        Output("transition-configured", "visible"),
        Output("transition-configured", "duration"),
        Output("transition-configured", "easing"),
        Input("transition-play", "n_clicks"),
        Input("transition-duration", "value"),
        Input("transition-easing", "value"),
    )
    app.clientside_callback(
        """function(status, count, error) {
        return JSON.stringify({status: status || 'idle', completed: count || 0, error: error || null}, null, 2);
    }""",
        Output("transition-lifecycle", "code"),
        Input("transition-configured", "status"),
        Input("transition-configured", "n_complete"),
        Input("transition-configured", "error"),
    )


DEMOS = (
    DemoSpec(
        "transition-presence",
        "transition",
        "进入与退出",
        "切换淡入淡出、滑动和缩放效果。",
        presence,
        python_callback="register_presence(app)",
        python_callback_dependencies=("register_presence",),
        source="dash",
    ),
    DemoSpec(
        "transition-collapse",
        "transition",
        "展开与收起",
        "平滑展开筛选条件，收起后保留已填写内容。",
        collapse,
        python_callback="register_collapse(app)",
        python_callback_dependencies=("register_collapse",),
        source="dash",
    ),
    DemoSpec(
        "transition-retention",
        "transition",
        "保留与销毁",
        "对比隐藏内容与退出后销毁内容的状态变化。",
        retention,
        python_callback="register_retention(app)",
        python_callback_dependencies=("register_retention",),
        source="dash",
    ),
    DemoSpec(
        "transition-content",
        "transition",
        "内容切换",
        "在任务摘要与详情之间淡入淡出。",
        content_switch,
        python_callback="register_content(app)",
        python_callback_dependencies=("register_content",),
        source="dash",
    ),
    DemoSpec(
        "transition-theme",
        "transition",
        "主题切换",
        "开关和按钮共同控制预览区域的圆形换肤效果。",
        theme_switch,
        python_callback="register_theme(app)",
        python_callback_dependencies=("register_theme",),
        source="dash",
    ),
    DemoSpec(
        "transition-configuration",
        "transition",
        "动画配置与状态",
        "调整时长和缓动曲线，观察动画状态与完成次数。",
        configuration,
        python_callback="register_configuration(app)",
        python_callback_dependencies=("register_configuration",),
        source="dash",
    ),
)
