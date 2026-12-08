from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec


def success():
    return dac.Result(
        status="success",
        title="成功购买云服务器 ECS！",
        subTitle="订单号：2017182818828182881。云服务器配置需要 1-5 分钟，请耐心等待。",
        extra=[
            dac.Button("进入控制台", type="primary"),
            dac.Button("再次购买"),
        ],
    )


def info():
    return dac.Result(
        status="info",
        title="您的操作已执行",
        extra=dac.Button("进入控制台", type="primary"),
    )


def warning():
    return dac.Result(
        status="warning",
        title="您的操作存在一些问题",
        extra=dac.Button("进入控制台", type="primary"),
    )


def forbidden():
    return dac.Result(
        status="403",
        title="403",
        subTitle="抱歉，您无权访问此页面。",
        extra=dac.Button("返回首页", type="primary"),
    )


def not_found():
    return dac.Result(
        status="404",
        title="404",
        subTitle="抱歉，您访问的页面不存在。",
        extra=dac.Button("返回首页", type="primary"),
    )


def server_error():
    return dac.Result(
        status="500",
        title="500",
        subTitle="抱歉，服务器发生了错误。",
        extra=dac.Button("返回首页", type="primary"),
    )


def error():
    return dac.Result(
        dac.Flex(
            [
                dac.Text("您提交的内容存在以下错误：", strong=True),
                error_detail("您的账户已被冻结。", "立即解冻", "#result-unfreeze"),
                error_detail("您的账户尚不具备申请资格。", "立即申请", "#result-apply"),
                html.Span("联系管理员解冻账户。", id="result-unfreeze"),
                html.Span("请核对资格要求后再提交。", id="result-apply"),
            ],
            vertical=True,
            gap="small",
        ),
        status="error",
        title="提交失败",
        subTitle="请检查并修改以下信息后再重新提交。",
        extra=[
            dac.Button("进入控制台", type="primary"),
            dac.Button("再次购买"),
        ],
    )


def error_detail(reason, label, target):
    return dac.Space(
        [
            dac.Icon(icon="close-circle-outlined", style={"color": "var(--ant-color-error)"}),
            dac.Text(reason),
            html.A(label, href=target),
        ],
        wrap=True,
    )


def custom_icon():
    return dac.Result(
        icon=dac.Icon(icon="smile-outlined", style={"color": "var(--ant-color-primary)"}),
        title="太好了，我们已经完成了所有操作！",
        extra=dac.Button("下一步", type="primary"),
    )


def semantic_style():
    return dac.Flex(
        [
            dac.Result(
                html.Div("内容区域"),
                status="info",
                title="classNames 对象",
                subTitle="这是副标题",
                extra=dac.Button("操作"),
                classNames={
                    "root": "dac-feedback-result-object",
                    "title": "dac-feedback-result-title",
                    "subTitle": "dac-feedback-result-subtitle",
                    "icon": "dac-feedback-result-icon",
                    "extra": "dac-feedback-result-extra",
                    "body": "dac-feedback-result-body",
                },
                styles={
                    "root": {"border": "2px dashed var(--ant-color-border)", "padding": 16},
                    "title": {"fontStyle": "italic", "color": "var(--ant-color-primary-text)"},
                    "subTitle": {"fontWeight": 700},
                    "icon": {"opacity": 0.8},
                    "extra": {"background": "var(--ant-color-fill-tertiary)", "padding": 8},
                    "body": {"background": "var(--ant-color-fill-alter)", "padding": 12},
                },
            ),
            dac.Result(
                id="result-semantic-controlled",
                status="success",
                title="函数式语义样式",
                subTitle="动态语义类名",
                extra=dac.Button("切换状态", id="result-semantic-toggle"),
                classNames={"function": "feedbackResult.classNames"},
                styles={"function": "feedbackResult.styles"},
            ),
        ],
        vertical=True,
        gap="large",
    )


RESULT_CALLBACK = """@app.callback(
    Output("result-semantic-controlled", "status"),
    Output("result-semantic-controlled", "title"),
    Input("result-semantic-toggle", "n_clicks"),
    prevent_initial_call=True,
)
def toggle_result_status(n_clicks):
    return ("error", "操作失败") if n_clicks % 2 else ("success", "操作成功")
"""

RESULT_JS = """
var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.feedbackResult = dacfuncs.feedbackResult || {};
dacfuncs.feedbackResult.classNames = function (info) {
    return {root: info.props.status === "error" ? "dac-feedback-result-error" : "dac-feedback-result-success"};
};
dacfuncs.feedbackResult.styles = function (info) {
    const type = info.props.status === "error" ? "error" : "success";
    return {
        root: {backgroundColor: `var(--ant-color-${type}-bg)`, border: `1px dashed var(--ant-color-${type}-border)`},
        title: {color: `var(--ant-color-${type}-text)`},
    };
};
"""

DEMOS = (
    DemoSpec("result-success", "result", "Success", "成功的结果", success),
    DemoSpec("result-info", "result", "Info", "展示处理结果", info),
    DemoSpec("result-warning", "result", "Warning", "警告类型的结果", warning),
    DemoSpec("result-403", "result", "403", "没有此页面的访问权限", forbidden),
    DemoSpec("result-404", "result", "404", "访问的页面不存在", not_found),
    DemoSpec("result-500", "result", "500", "服务器发生错误", server_error),
    DemoSpec("result-error", "result", "Error", "复杂的错误反馈", error),
    DemoSpec("result-custom-icon", "result", "自定义图标", "使用 Dash Icon 自定义结果图标", custom_icon),
    DemoSpec(
        "result-style-class",
        "result",
        "自定义语义结构的样式和类",
        "对比对象配置与按状态变化的语义类名和样式。",
        semantic_style,
        python_callback=RESULT_CALLBACK,
        javascript=RESULT_JS,
    ),
)
