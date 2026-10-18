from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ...spec import DemoSpec

BASIC_SYNTAX = """
infographic list-row-simple-horizontal-arrow
data
  title 产品交付流程
  lists
    - label 需求确认
      desc 明确目标与范围
    - label 方案设计
      desc 完成信息架构
    - label 开发实现
      desc 构建并持续验证
    - label 发布复盘
      desc 上线并沉淀经验
""".strip()

SWOT_SYNTAX = """
infographic compare-swot
data
  title SWOT分析
  desc 通过全面分析内外部因素，指导企业战略制定与调整
  compares
    - label Strengths
      children
        - label 领先的技术研发能力
        - label 完善的供应链体系
        - label 高效的客户服务机制
        - label 成熟的管理团队
        - label 良好的用户口碑
        - label 稳定的产品质量
    - label Weaknesses
      children
        - label 品牌曝光度不足
        - label 产品线更新缓慢
        - label 市场渠道单一
        - label 运营成本较高
        - label 组织决策效率偏低
        - label 用户增长放缓
    - label Opportunities
      children
        - label 数字化转型趋势加速
        - label 新兴市场持续扩展
        - label 政策利好推动行业发展
        - label 智能化应用场景增加
        - label 跨界合作机会增多
        - label 用户消费升级趋势
    - label Threats
      children
        - label 行业竞争日益激烈
        - label 用户需求快速变化
        - label 市场进入门槛降低
        - label 供应链风险上升
        - label 数据与安全挑战加剧
        - label 宏观经济不确定性
""".strip()

JSON_OPTIONS = {
    "template": "list-row-simple-horizontal-arrow",
    "data": {
        "title": "Dash 组件转换流程",
        "lists": [
            {"label": "React API", "desc": "确认属性和生命周期"},
            {"label": "Dash Props", "desc": "建立 JSON 序列化边界"},
            {"label": "异步构建", "desc": "拆分独立 webpack chunk"},
            {"label": "验证发布", "desc": "完成类型、浏览器和打包测试"},
        ],
    },
}

ALTERNATE_SYNTAX = """
infographic list-row-simple-horizontal-arrow
data
  title 数据产品迭代
  lists
    - label 采集
      desc 汇聚可信数据
    - label 分析
      desc 识别关键趋势
    - label 决策
      desc 转化为行动方案
    - label 评估
      desc 持续衡量业务结果
""".strip()


def basic():
    return dac.Infographic(options=BASIC_SYNTAX, className="usage-infographic-demo", style={"height": 360})


def swot():
    return dac.Infographic(options=SWOT_SYNTAX, className="usage-infographic-demo", style={"height": 560})


def json_options():
    return dac.Infographic(
        options=JSON_OPTIONS,
        className="usage-infographic-demo",
        config={"padding": 24, "editable": False},
        style={"height": 360},
    )


def dynamic():
    return dac.Flex(
        [
            dac.Button("切换内容", id="infographic-update-trigger", type="primary"),
            dac.Infographic(
                id="infographic-dynamic", options=BASIC_SYNTAX, className="usage-infographic-demo", style={"height": 360}
            ),
        ],
        vertical=True,
        gap="middle",
    )


def editable():
    return dac.Infographic(
        options=BASIC_SYNTAX,
        className="usage-infographic-demo",
        config={"editable": True},
        style={"height": 360},
    )


def export_image():
    return dac.Infographic(
        options=BASIC_SYNTAX,
        className="usage-infographic-demo",
        export={
            "format": "png",
            "filename": "dash-infographic",
            "pixelRatio": 2,
        },
        style={"height": 360},
    )


LLM_STREAM_URL = "/infographic-llm-sse"
LLM_ERROR_EVENT = "llm-error"

INFOGRAPHIC_LLM_PROMPT = "请生成一张‘客户增长引擎’信息图，用横向箭头流程展示八个增长环节：线索获取 18.6（渠道投放与内容获客）、转化提效 12.4（线索评分与自动跟进）、复购提升 9.8（会员体系与权益运营）、口碑传播 6.2（社群激励与推荐裂变）、客户成功 7.1（培训支持与使用激活）、产品增长 10.2（试用转化与功能引导）、数据洞察 8.5（关键指标与归因分析）、生态合作 5.4（联合营销与资源互换）。每个环节使用语义匹配的图标，并用箭头体现连续增长路径。"  # noqa: E501

INFOGRAPHIC_LLM_PROMPT_EN = (
    "Create a Customer Growth Engine infographic as a horizontal arrow flow with eight stages: "
    "Lead Acquisition 18.6 (advertising and content acquisition), Conversion Efficiency 12.4 "
    "(lead scoring and automated follow-up), Repeat Purchases 9.8 (membership and benefit operations), "
    "Word of Mouth 6.2 (community incentives and referral growth), Customer Success 7.1 "
    "(training, support, and activation), Product-led Growth 10.2 (trial conversion and feature guidance), "
    "Data Insights 8.5 (key metrics and attribution analysis), and Ecosystem Partnerships 5.4 "
    "(joint marketing and resource exchange). Use a semantically matching icon for every stage and arrows "
    "to communicate a continuous growth path."
)

INFOGRAPHIC_LLM_HINT = "点击生成可查看预录制的信息图语法流；演示不会请求 LLM。查看示例代码可了解真实接入方式。"
INFOGRAPHIC_LLM_HINT_EN = (
    "Generate a prerecorded Infographic syntax stream; the demo does not call an LLM. "
    "View the example code for a live integration."
)

LLM_START_JS = """function (nClicks, prompt) {
    if (!nClicks) return [dash_clientside.no_update, dash_clientside.no_update, dash_clientside.no_update];
    return [{prompt: String(prompt || "")}, "open", null];
}"""

LLM_RENDER_JS = """function (content, status, message) {
    const streaming = status === "CONNECTING" || status === "CONNECTED";
    const english = document.documentElement.lang === "en-us";
    if (message && message.event === "llm-error") {
        return [
            dash_clientside.no_update,
            dash_clientside.no_update,
            english ? "Generate Infographic" : "生成信息图",
            false
        ];
    }
    const syntax = String(content || "")
        .replace(/^```(?:infographic)?\\s*\\n?/, "")
        .replace(/\\n?```\\s*$/, "")
        .trimEnd();
    return [
        syntax,
        syntax,
        streaming ? (english ? "Generating..." : "流式生成中...") : (english ? "Generate Infographic" : "生成信息图"),
        streaming
    ];
}"""


def llm_generation():
    return dac.Flex(
        [
            dac.EventSource(
                id="infographic-llm-source",
                url=LLM_STREAM_URL,
                method="POST",
                body={"prompt": INFOGRAPHIC_LLM_PROMPT},
                events=[LLM_ERROR_EVENT],
                immediate=False,
                autoReconnect=False,
                streamDataThrottle=40,
                style={"display": "none"},
            ),
            dac.TextAreaInput(
                id="infographic-llm-prompt",
                value=INFOGRAPHIC_LLM_PROMPT,
                readOnly=True,
                autoSize={"minRows": 5, "maxRows": 8},
            ),
            dac.Text(INFOGRAPHIC_LLM_HINT, id="infographic-llm-hint", type="secondary"),
            dac.Flex(
                [
                    dac.Button(
                        "生成信息图",
                        id="infographic-llm-generate",
                        type="primary",
                        autoInsertSpace=False,
                    ),
                ],
                align="center",
                gap="small",
                wrap=True,
            ),
            html.Div(
                [
                    dac.Highlight(
                        "",
                        id="infographic-llm-syntax",
                        language="plain",
                        showLineNumbers=True,
                        theme="system",
                        style={"minHeight": 200, "maxHeight": 320, "overflowY": "auto"},
                        className="m-0 min-w-0 rounded-none border-0",
                    ),
                    html.Div(
                        dac.Infographic(
                            id="infographic-llm-result",
                            options="",
                            className="usage-infographic-demo",
                            export={"format": "png", "filename": "openai-infographic"},
                            style={"height": "100%", "width": "100%"},
                        ),
                        style={"height": "clamp(360px, 52vw, 620px)"},
                        className="min-w-0 border-0 border-t border-solid border-[var(--ant-color-border)]",
                    ),
                ],
                className=(
                    "flex min-w-0 flex-col overflow-hidden rounded-lg border border-solid border-[var(--ant-color-border)]"
                ),
            ),
        ],
        vertical=True,
        gap="middle",
    )


def infographic_openai_source(prompt, generate_label, generating_label):
    render_js = f"""function (content, status, message) {{
    const streaming = status === "CONNECTING" || status === "CONNECTED";
    if (message && message.event === "llm-error") {{
        return [
            dash_clientside.no_update,
            dash_clientside.no_update,
            {generate_label!r},
            false
        ];
    }}
    const syntax = String(content || "")
        .replace(/^```(?:infographic)?\\s*\\n?/, "")
        .replace(/\\n?```\\s*$/, "")
        .trimEnd();
    return [syntax, syntax, streaming ? {generating_label!r} : {generate_label!r}, streaming];
}}"""
    return f'''from collections.abc import AsyncIterator
from os import getenv

from dash import Input, Output, State, html
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

import dash_antd_components as dac
from dash_antd_components.prompts import infographic

INFOGRAPHIC_PROMPT = {prompt!r}
client = AsyncOpenAI()


class GenerateRequest(BaseModel):
    prompt: str

layout = dac.Flex(
    [
        dac.EventSource(
            id="infographic-llm-source",
            url="/infographic-llm-sse",
            method="POST",
            body={{"prompt": INFOGRAPHIC_PROMPT}},
            events=["llm-error"],
            immediate=False,
            autoReconnect=False,
            style={{"display": "none"}},
        ),
        dac.TextAreaInput(
            id="infographic-llm-prompt",
            value=INFOGRAPHIC_PROMPT,
            readOnly=True,
            autoSize={{"minRows": 5, "maxRows": 8}},
        ),
        dac.Button({generate_label!r}, id="infographic-llm-generate", type="primary"),
        dac.Highlight(code="", id="infographic-llm-syntax", language="plain", showLineNumbers=True, theme="system"),
        html.Div(
            dac.Infographic(
                id="infographic-llm-result",
                options="",
                className="usage-infographic-demo",
                export={{"format": "png", "filename": "openai-infographic"}},
                style={{"height": 520, "width": "100%"}},
            )
        ),
    ],
    vertical=True,
    gap="middle",
)


app.clientside_callback(
    r"""{LLM_START_JS}""",
    Output("infographic-llm-source", "body"),
    Output("infographic-llm-source", "operation"),
    Output("infographic-llm-source", "message"),
    Input("infographic-llm-generate", "n_clicks"),
    State("infographic-llm-prompt", "value"),
    prevent_initial_call=True,
)

app.clientside_callback(
    r"""{render_js}""",
    Output("infographic-llm-syntax", "code"),
    Output("infographic-llm-result", "options"),
    Output("infographic-llm-generate", "children"),
    Output("infographic-llm-generate", "loading"),
    Input("infographic-llm-source", "streamData"),
    Input("infographic-llm-source", "status"),
    Input("infographic-llm-source", "message"),
)


@app.callback(
    Input("infographic-llm-source", "message"),
    prevent_initial_call=True,
)
def on_error(message):
    if isinstance(message, dict) and message.get("event") == "llm-error":
        raise RuntimeError(message.get("data") or "OpenAI streaming failed")


@app.server.post("/infographic-llm-sse")
async def infographic_llm_sse(payload: GenerateRequest):
    async def generate() -> AsyncIterator[str]:
        index = 0
        try:
            stream = await client.chat.completions.create(
                model=getenv("OPENAI_MODEL", "gpt-5-mini"),
                messages=[
                    {{"role": "system", "content": infographic.system_prompt}},
                    {{"role": "user", "content": payload.prompt}},
                ],
                stream=True,
            )
            async for event in stream:
                chunk = event.choices[0].delta.content or ""
                if chunk:
                    data = "\\n".join(f"data: {{line}}" for line in chunk.split("\\n"))
                    yield f"id: {{index}}\\n{{data}}\\n\\n"
                    index += 1
        except Exception as error:
            detail = " ".join(str(error).split()) or error.__class__.__name__
            yield f"event: llm-error\\ndata: OpenAI streaming failed: {{detail}}\\n\\n"

    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={{
            "Cache-Control": "no-cache, no-transform",
            "X-Accel-Buffering": "no",
        }},
    )
'''


INFOGRAPHIC_OPENAI_SOURCES = {
    "zh-cn": infographic_openai_source(INFOGRAPHIC_LLM_PROMPT, "生成信息图", "流式生成中..."),
    "en-us": infographic_openai_source(INFOGRAPHIC_LLM_PROMPT_EN, "Generate Infographic", "Generating..."),
}


DEMOS = (
    DemoSpec(
        "infographic-basic",
        "infographic",
        "信息图语法",
        "直接传入 AntV Infographic DSL 字符串生成流程信息图。",
        basic,
        wide=True,
    ),
    DemoSpec(
        "infographic-json-options",
        "infographic",
        "JSON 配置",
        "使用 JSON 安全的 template、data 与 config 配置生成信息图。",
        json_options,
        wide=True,
    ),
    DemoSpec(
        "infographic-swot",
        "infographic",
        "SWOT 分析",
        "使用 compare-swot 模板展示优势、劣势、机会和威胁分析。",
        swot,
        wide=True,
    ),
    DemoSpec(
        "infographic-dynamic",
        "infographic",
        "动态更新",
        "通过普通 Dash 回调替换 options，复用组件实例重新渲染信息图。",
        dynamic,
        wide=True,
    ),
    DemoSpec(
        "infographic-editable",
        "infographic",
        "可编辑信息图",
        "设置 config editable 为 True，启用文本双击编辑、元素拖拽等内置信息图编辑能力。",
        editable,
        wide=True,
    ),
    DemoSpec(
        "infographic-export-image",
        "infographic",
        "导出与下载图片",
        "使用 export 配置启用内置按钮，直接导出并下载 PNG 或 SVG 图片。",
        export_image,
        wide=True,
    ),
    DemoSpec(
        "infographic-llm-generation",
        "infographic",
        "LLM 生成信息图",
        ("使用只读提示词和预录制结果模拟流式生成信息图语法；示例代码展示真实 LLM 接入方式。"),
        llm_generation,
        wide=True,
        source="dash",
        python_source_by_locale=INFOGRAPHIC_OPENAI_SOURCES,
    ),
)
