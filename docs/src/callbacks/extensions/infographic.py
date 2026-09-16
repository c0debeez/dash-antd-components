"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...layouts.extensions.infographic.layout import (
    INFOGRAPHIC_LLM_HINT,
    INFOGRAPHIC_LLM_HINT_EN,
    INFOGRAPHIC_LLM_PROMPT,
    INFOGRAPHIC_LLM_PROMPT_EN,
    LLM_RENDER_JS,
    LLM_START_JS,
)
from ...utils.i18n import localize_source, normalize_locale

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


def register_callbacks(app):
    @app.callback(
        Output("infographic-dynamic", "options"),
        Input("infographic-update-trigger", "n_clicks"),
        State("usage-locale", "data"),
        prevent_initial_call=True,
    )
    def update_infographic(n_clicks, locale):
        syntax = ALTERNATE_SYNTAX if n_clicks % 2 else BASIC_SYNTAX
        return localize_source(syntax, locale)

    @app.callback(
        Output("infographic-llm-prompt", "value"),
        Output("infographic-llm-hint", "children"),
        Input("usage-preferences", "data"),
    )
    def localize_llm_demo(preferences):
        if normalize_locale(preferences) == "en-us":
            return INFOGRAPHIC_LLM_PROMPT_EN, INFOGRAPHIC_LLM_HINT_EN
        return INFOGRAPHIC_LLM_PROMPT, INFOGRAPHIC_LLM_HINT

    app.clientside_callback(
        LLM_START_JS,
        Output("infographic-llm-source", "body"),
        Output("infographic-llm-source", "operation"),
        Output("infographic-llm-source", "message"),
        Input("infographic-llm-generate", "n_clicks"),
        State("infographic-llm-prompt", "value"),
        prevent_initial_call=True,
    )
    app.clientside_callback(
        LLM_RENDER_JS,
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
            raise RuntimeError(message.get("data") or "OpenAI 流式生成失败")
