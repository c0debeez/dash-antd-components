from __future__ import annotations

from dash import html

import dash_antd_components as dac

from ....api.services.llm_fixtures import prerecorded_response
from ....utils.demo_prompts import INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_PROMPT_EN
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


def prerecorded_syntax(prompt):
    return prerecorded_response("infographic", prompt).removeprefix("```infographic\n").removesuffix("\n```")


def prerecorded_example():
    syntax = prerecorded_syntax(INFOGRAPHIC_LLM_PROMPT)
    return html.Div(
        [
            dac.Highlight(
                code=syntax,
                id="infographic-example-syntax",
                language="plain",
                showLineNumbers=True,
                theme="system",
                style={"minHeight": 200, "maxHeight": 320, "overflowY": "auto"},
                className="m-0 min-w-0 rounded-none border-0",
            ),
            html.Div(
                dac.Infographic(
                    id="infographic-example-result",
                    options=syntax,
                    className="usage-infographic-demo",
                    export={"format": "png", "filename": "infographic-example"},
                    style={"height": "100%", "width": "100%"},
                ),
                style={"height": "clamp(360px, 52vw, 620px)"},
                className="min-w-0 border-0 border-t border-solid border-[var(--ant-color-border)]",
            ),
        ],
        className="flex min-w-0 flex-col overflow-hidden rounded-lg border border-solid border-[var(--ant-color-border)]",
    )


def infographic_example_source(prompt):
    syntax = prerecorded_syntax(prompt)
    return (
        "import dash_antd_components as dac\n\n"
        f"layout = dac.Infographic(options={syntax!r}, export=True, style={{'height': 560}})\n"
    )


INFOGRAPHIC_EXAMPLE_SOURCES = {
    "zh-cn": infographic_example_source(INFOGRAPHIC_LLM_PROMPT),
    "en-us": infographic_example_source(INFOGRAPHIC_LLM_PROMPT_EN),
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
        "infographic-prerecorded",
        "infographic",
        "预录信息图",
        "直接展示本地预录的信息图语法与渲染结果，无需生成接口。",
        prerecorded_example,
        wide=True,
        source="dash",
        python_source_by_locale=INFOGRAPHIC_EXAMPLE_SOURCES,
    ),
)
