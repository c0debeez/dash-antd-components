"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output, State

from ...layouts.extensions.infographic.layout import (
    INFOGRAPHIC_LLM_PROMPT,
    INFOGRAPHIC_LLM_PROMPT_EN,
    prerecorded_syntax,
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
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def update_infographic(n_clicks, locale):
        syntax = ALTERNATE_SYNTAX if n_clicks % 2 else BASIC_SYNTAX
        return localize_source(syntax, locale)

    @app.callback(
        Output("infographic-example-syntax", "code"),
        Output("infographic-example-result", "options"),
        Input("locale", "data"),
        Input("infographic-example-result", "id"),
    )
    def localize_prerecorded_example(locale_value, _component_id):
        prompt = INFOGRAPHIC_LLM_PROMPT_EN if normalize_locale(locale_value) == "en-us" else INFOGRAPHIC_LLM_PROMPT
        syntax = prerecorded_syntax(prompt)
        return syntax, syntax
