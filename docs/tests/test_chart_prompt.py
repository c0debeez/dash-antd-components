import asyncio
import inspect
import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

from openai import AsyncOpenAI
from src.api.services.chart import generate_chart_options, is_d3_format, normalize_chart_options
from src.api.services.chart_retrieval import search_chart_examples
from src.api.services.llm_fixtures import prerecorded_response
from src.config import Settings
from src.layouts.extensions.chart.layout import DEMOS as CHART_DEMOS
from src.layouts.extensions.chart.layout import (
    OPENAI_CHART_PROMPT,
    OPENAI_CHART_PROMPT_EN,
    OPENAI_PROMPT_SCENARIOS,
    chart_scenarios,
    selected_chart,
)

from dash_antd_components.prompts import chart


class FakeChatCompletions:
    def __init__(self, output):
        self.output = output
        self.request = None

    async def create(self, **request):
        self.request = request
        content = json.dumps(self.output)
        message = SimpleNamespace(content=content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_retrieved_pareto_example_separates_units_and_localizes_visible_titles():
    options = search_chart_examples("质量问题帕累托分析", 1)[0]["options"]
    bars, line, points = options["children"]
    assert bars["scale"]["y"]["key"] != line["scale"]["y"]["key"]
    assert line["scale"]["y"] == points["scale"]["y"] == {"key": "cumulative", "domain": [0, 1], "nice": False}
    assert "shape" not in line["encode"]
    assert options["padding"] == "auto"
    assert options["clip"] is True
    assert options["insetTop"] > 0
    assert options["legend"]["color"]["position"] == "top"
    assert options["axis"]["x"]["title"] == "问题原因"
    assert bars["axis"]["y"]["title"] == "数量（条）"
    assert line["axis"]["y"]["position"] == "right"
    assert line["axis"]["y"]["title"] == "累计占比"
    assert line["axis"]["y"]["labelFormatter"] == ".0%"
    assert options["interaction"]["tooltip"]["shared"] is True
    assert bars["tooltip"]["items"] == [{"field": "count", "name": "数量（条）", "valueFormatter": ",.0f"}]
    assert line["tooltip"]["items"] == [{"field": "pct", "name": "累计占比", "valueFormatter": ".1%"}]
    assert points["tooltip"] is False
    assert points["style"]["stroke"] == line["style"]["stroke"]
    total = sum(row["count"] for row in options["data"])
    cumulative = 0
    for row in options["data"]:
        cumulative += row["count"]
        assert row["pct"] == cumulative / total
    assert options["data"][-1]["pct"] == 1


def test_chart_system_prompt_targets_json_safe_dash_options():
    assert chart.system_prompt.startswith("# G2 图表生成规范")
    assert len(chart.system_prompt) < 10000
    assert "```json" not in chart.system_prompt
    assert "装配偏差" not in chart.system_prompt
    assert "dash_antd_components.Chart(options=<result>)" in chart.system_prompt
    assert "Critical: Output Language Follows User Input" in chart.system_prompt
    assert "The language used in this prompt or in the examples" in chart.system_prompt
    assert "最新用户输入的主要语言" in chart.system_prompt
    assert "用户明确指定的展示语言 > 最新自然语言请求的主要语言" in chart.system_prompt
    assert "Chinese request => Chinese display text; English request => English display text." in chart.system_prompt
    assert "英文 JSON 键或技术名词不代表要求英文" in chart.system_prompt
    assert "各自的 `tooltip.items[].name`" in chart.system_prompt
    assert "英文输入或明确要求英文时" in chart.system_prompt
    assert "`data` 中的展示文本、图例、X/Y 轴" in chart.system_prompt
    assert "`formatter` 只能是合法、语言无关的 D3 format" in chart.system_prompt
    assert "Critical: Preserve User Data and Intent" in chart.system_prompt
    assert "数值、类别、顺序、单位、精度" in chart.system_prompt
    assert "不伪造、删除或合并用户数据" in chart.system_prompt
    assert "Critical: Output One JSON Object Only" in chart.system_prompt
    assert "Critical: Use G2 v5 Spec Mode Only" in chart.system_prompt
    assert "Critical: Renderability Over Decoration" in chart.system_prompt
    assert "不猜测未注册组件" in chart.system_prompt
    assert "严禁生成 `encode.sequential`" in chart.system_prompt
    assert "能被 `JSON.stringify` 序列化" in chart.system_prompt
    assert "Content Retrieval Service" not in chart.system_prompt
    assert "<chart_retrieval_context>" not in chart.system_prompt
    assert "自然语言与默认数据格式" in chart.system_prompt
    assert "优先使用内联记录数组" in chart.system_prompt
    assert "G2 Spec 结构" in chart.system_prompt
    assert "生成规则" in chart.system_prompt
    assert "合法 Mark" in chart.system_prompt
    assert "图表选择" in chart.system_prompt
    assert "检索参考" in chart.system_prompt
    assert "<chart_examples>" in chart.system_prompt
    assert "检索排序不是正确性保证" in chart.system_prompt
    assert "无相关参考时使用通用图形语法" in chart.system_prompt
    assert "Dash 组件适配" in chart.system_prompt
    assert "自检清单" in chart.system_prompt
    assert "G2 v5 Spec Mode" in chart.system_prompt
    assert "禁止输出 JavaScript/Python 函数" in chart.system_prompt
    assert "禁止 `encode.sequential`" in chart.system_prompt
    assert 'scale.color.type: "sequential"' in chart.system_prompt
    assert "formatter 字符串只能是合法 D3 format" in chart.system_prompt
    assert "`coordinate.type` 只能使用已注册" in chart.system_prompt
    assert "`coordinate.transform` 只允许已注册" in chart.system_prompt
    assert "明确禁止 `reflectX`、`reflectY`" in chart.system_prompt
    assert "使用 `scale.y.range: [0, 1]`" in chart.system_prompt
    assert '`shareLabel: "32%"`' in chart.system_prompt
    assert "`beeswarm`" in chart.system_prompt
    assert "`wordCloud`, `gauge`, `liquid`, `sunburst`" in chart.system_prompt
    assert "通过 `@antv/g2-extension-plot` 注册" in chart.system_prompt
    assert "层级根节点必须放在 `data.value` 中" in chart.system_prompt
    assert "禁止把层级根节点直接赋给 `data`" in chart.system_prompt
    assert '不要输出\n`style.labelText: "name"`' in chart.system_prompt
    assert '`encode.color: "name"`' in chart.system_prompt
    assert "导致 `NaN`、重复名称或单色图形" in chart.system_prompt
    assert "使用合法的 `valueFormatter`" in chart.system_prompt
    assert "`padding` 只能是单个数字" in chart.system_prompt
    assert "不使用白色或近白色作为主要填充色" in chart.system_prompt
    assert "`~s万`" in chart.system_prompt
    assert '`displayLabel: "品牌 32%"`' in chart.system_prompt
    assert "G2 Chart Generation Specification" not in chart.system_prompt
    assert "Default to an inline array of records" not in chart.system_prompt
    assert not hasattr(chart, "system_prompt_en")
    assert not hasattr(chart, "system_prompt_for")


def test_generated_tooltip_localization_keeps_binding_fields_and_number_formats():
    for count_name, share_name in [("数量", "累计占比"), ("Count", "Cumulative share")]:
        options = normalize_chart_options(
            {
                "type": "line",
                "data": [{"category": "A", "count": 62, "cumulativeShare": 0.88}],
                "encode": {"x": "category", "y": "cumulativeShare"},
                "tooltip": {
                    "title": "category",
                    "items": [
                        {"field": "count", "name": count_name, "valueFormatter": ",.0f"},
                        {"field": "cumulativeShare", "name": share_name, "valueFormatter": ".1%"},
                    ],
                },
            }
        )
        assert options["data"][0] == {"category": "A", "count": 62, "cumulativeShare": 0.88}
        assert options["tooltip"]["items"] == [
            {"field": "count", "name": count_name, "valueFormatter": ",.0f"},
            {"field": "cumulativeShare", "name": share_name, "valueFormatter": ".1%"},
        ]


def test_generate_chart_options_uses_explicit_async_openai_client():
    chat_completions = FakeChatCompletions(
        {
            "type": "line",
            "data": [{"month": "Jan", "value": 38}],
            "encode": {"x": "month", "y": "value"},
        }
    )
    client = cast(AsyncOpenAI, cast(Any, SimpleNamespace(chat=SimpleNamespace(completions=chat_completions))))
    options = asyncio.run(
        generate_chart_options(
            "Generate a monthly sales line chart",
            client,
            Settings(openai_model="test-model"),
        )
    )

    assert options["type"] == "line"
    request = chat_completions.request
    assert request is not None
    assert request["model"] == "test-model"
    assert request["messages"][0] == {"role": "system", "content": chart.system_prompt}
    assert request["messages"][1]["role"] == "system"
    assert request["messages"][1]["content"].startswith("Use these retrieved JSON-safe dac.Chart examples")
    assert "<chart_examples>" in request["messages"][1]["content"]
    assert "not the language of these references or data keys" in request["messages"][1]["content"]
    assert request["messages"][2] == {"role": "user", "content": "Generate a monthly sales line chart"}
    assert request["response_format"] == {"type": "json_object"}
    assert request["extra_body"] == {"thinking": {"type": "disabled"}}


def test_generate_chart_options_uses_explicit_dependencies():
    service_source = inspect.getsource(generate_chart_options)

    assert "current_app" not in service_source
    assert "client: AsyncOpenAI" in service_source
    assert "settings: Settings" in service_source
    assert "await client.chat.completions.create" in service_source


def test_chart_generated_options_remove_invalid_formatters():
    options = normalize_chart_options(
        {
            "axis": {"x": {"labelFormatter": "value"}, "y": {"formatter": "~s万"}},
            "labels": [
                {"text": "share", "formatter": ".0%"},
                {"text": "share", "formatter": "(d) => `${d['brand']} ${d['share']}%`"},
                {"text": "shareLabels", "formatter": "brand shareLabels"},
            ],
        }
    )

    assert "labelFormatter" not in options["axis"]["x"]
    assert "formatter" not in options["axis"]["y"]
    assert options["labels"][0]["formatter"] == ".0%"
    assert "formatter" not in options["labels"][1]
    assert "formatter" not in options["labels"][2]
    assert is_d3_format("~s")
    assert is_d3_format(",.0f")
    assert not is_d3_format("~s万")


def test_chart_generated_options_defer_semantic_text_colors_to_theme():
    options = normalize_chart_options(
        {
            "type": "view",
            "title": {"title": "Market share", "titleFill": "#333"},
            "axis": {"y": {"labelFill": "#333", "gridStroke": "#ddd"}},
            "legend": {"color": {"title": "Brand", "itemLabelFill": "#333"}},
            "children": [
                {
                    "type": "interval",
                    "labels": [
                        {
                            "text": "displayLabel",
                            "fill": "#333",
                            "style": {"color": "#333", "fontWeight": "bold"},
                        }
                    ],
                    "style": {"fill": "#1677ff"},
                }
            ],
        }
    )

    assert "titleFill" not in options["title"]
    assert "labelFill" not in options["axis"]["y"]
    assert options["axis"]["y"]["gridStroke"] == "#ddd"
    assert "itemLabelFill" not in options["legend"]["color"]
    assert "fill" not in options["children"][0]["labels"][0]
    assert "color" not in options["children"][0]["labels"][0]["style"]
    assert options["children"][0]["labels"][0]["style"]["fontWeight"] == "bold"
    assert options["children"][0]["style"]["fill"] == "#1677ff"


def test_chart_generated_radar_layout_is_normalized_without_text_colors():
    options = normalize_chart_options(
        {
            "type": "view",
            "data": [{"item": "Design", "series": "A", "score": 80}],
            "coordinate": {"type": "polar", "outerRadius": 1},
            "scale": {"x": {"domain": ["Design"]}},
            "axis": {
                "x": {"title": "Capability", "labelFill": "#333"},
                "y": {"title": "Score", "labelFill": "#333", "zIndex": 0},
            },
            "children": [
                {"type": "area", "encode": {"x": "item", "y": "score", "color": "series"}},
                {"type": "line", "encode": {"x": "item", "y": "score", "color": "series"}},
            ],
        }
    )

    assert options["coordinate"] == {"type": "polar", "outerRadius": 0.8}
    assert options["scale"]["x"] == {"domain": ["Design"], "padding": 0.5, "align": 0}
    assert options["axis"]["x"] == {"title": False, "tick": False, "grid": True}
    assert options["axis"]["y"] == {"title": False, "zIndex": 1}


def test_chart_generated_polar_interval_layout_is_not_treated_as_radar():
    options = {
        "type": "interval",
        "coordinate": {"type": "polar", "outerRadius": 1},
        "axis": {"x": {"title": "Year"}, "y": {"title": "Population"}},
    }

    assert normalize_chart_options(options) == options


def test_chart_generated_options_repair_sequential_encoding():
    options = normalize_chart_options(
        {
            "type": "cell",
            "encode": {"x": "weekday", "y": "period", "sequential": "tickets"},
            "scale": {"color": {"palette": "gnBu"}},
        }
    )

    assert options["encode"] == {"x": "weekday", "y": "period", "color": "tickets"}
    assert options["scale"]["color"] == {"palette": "gnBu", "type": "sequential"}


def test_chart_generated_options_remove_unusable_sequential_encoding():
    options = normalize_chart_options(
        {
            "type": "cell",
            "encode": {"x": "weekday", "y": "period", "sequential": True},
        }
    )

    assert options["encode"] == {"x": "weekday", "y": "period"}
    assert "scale" not in options


def test_chart_generated_treemap_uses_builtin_hierarchy_labels_and_colors():
    options = normalize_chart_options(
        {
            "type": "treemap",
            "data": {"value": {"name": "root", "children": [{"name": "Product", "value": 860}]}},
            "encode": {"value": "value", "color": "name"},
            "scale": {"color": {"type": "ordinal"}},
            "style": {"labelText": "name", "labelFormatter": "~s", "labelFontSize": 12},
            "labels": [
                {"text": "name", "position": "top-left"},
                {"text": "value", "position": "bottom-right", "formatter": "~s"},
            ],
            "tooltip": {
                "title": "name",
                "items": [{"field": "value", "name": "Revenue", "formatter": "~s"}],
            },
            "legend": {"color": {"title": "Business"}},
        }
    )

    assert options["encode"] == {"value": "value"}
    assert options["style"] == {"labelFontSize": 12}
    assert options["labels"] == [{"text": "value", "position": "bottom-right", "formatter": "~s"}]
    assert options["tooltip"] == {"items": [{"field": "value", "name": "Revenue", "valueFormatter": "~s"}]}
    assert "scale" not in options
    assert "legend" not in options


def test_chart_prompt_documents_treemap_and_bubble_rendering_constraints():
    assert '`encode.color: "name"`' in chart.system_prompt
    assert '`encode.shape: "point"`' in chart.system_prompt
    assert "`legend.size: false`" in chart.system_prompt
    assert "`scale.x.domain`、`scale.y.domain`" in chart.system_prompt


def test_chart_scenarios_render_immediately_without_generation_api():
    demo = next(item for item in CHART_DEMOS if item.id == "chart-scenarios")
    props = chart_scenarios().to_plotly_json()["props"]
    selector, description, result, code = props["children"]
    assert selector.id == "chart-scenario"
    assert len(selector.options) == 10
    assert description.children == OPENAI_CHART_PROMPT
    assert result.options == prerecorded_response("chart", OPENAI_CHART_PROMPT)
    assert code.language == "python"
    for locale, prompt in (("zh-cn", OPENAI_CHART_PROMPT), ("en-us", OPENAI_CHART_PROMPT_EN)):
        source = demo.python_source_for(locale)
        compile(source, "<chart-scenario>", "exec")
        assert "dac.Chart(" in source
        assert "EventSource" not in source
        assert "AsyncOpenAI" not in source
        assert "@app.server" not in source
        assert "options=" in source
        assert str(prerecorded_response("chart", prompt)["type"]) in source
    callback_source = inspect.getsource(__import__("src.callbacks.extensions.chart", fromlist=["register_callbacks"]))
    assert 'Input("chart-scenario", "value")' in callback_source
    assert 'Output("chart-scenario-result", "options")' in callback_source
    assert "chart-openai-source" not in callback_source
    markdown = (Path(__file__).parents[1] / "src/resources/markdown/extensions/chart.md").read_text(encoding="utf-8")
    assert "<!-- demo:chart-scenarios -->" in markdown
    assert "<!-- demo:chart-openai -->" not in markdown


def test_every_chart_demo_prompt_has_valid_prerecorded_options():
    from dash_antd_components.validators.chart import validate_options

    for translations in OPENAI_PROMPT_SCENARIOS.values():
        for item in translations.values():
            options = prerecorded_response("chart", item["prompt"])
            assert not validate_options(options)
            assert options.get("type") != "view" or options.get("children")


def test_curated_chart_demos_have_renderable_data_and_expected_marks():
    expected_types = {
        "market-share": "interval",
        "service-heatmap": "cell",
        "conversion-flow": "sankey",
        "product-radar": "view",
        "delivery-boxplot": "boxplot",
    }
    for scenario, chart_type in expected_types.items():
        for item in OPENAI_PROMPT_SCENARIOS[scenario].values():
            options = prerecorded_response("chart", item["prompt"])
            assert options["type"] == chart_type
            assert options["animate"] is False

            if scenario == "market-share":
                assert [row["share"] for row in options["data"]] == [0.32, 0.24, 0.18, 0.14, 0.12]
            elif scenario == "service-heatmap":
                assert len(options["data"]) == 35
                assert len({row["weekday"] for row in options["data"]}) == 7
                assert len({row["period"] for row in options["data"]}) == 5
                assert all(isinstance(row[options["encode"]["color"]], int) for row in options["data"])
            elif scenario == "conversion-flow":
                links = options["data"]["value"]["links"]
                assert links and sum(link["value"] for link in links if link["value"] in (2750, 1280)) >= 4030
            elif scenario == "product-radar":
                assert len(options["data"]) == 12
                assert {child["type"] for child in options["children"]} >= {"area", "line", "point"}
            elif scenario == "delivery-boxplot":
                assert len(options["data"]) == 36
                assert len({row[options["encode"]["x"]] for row in options["data"]}) == 4


def test_chart_component_page_includes_sunburst_demo():
    props = selected_chart("sunburst").to_plotly_json()["props"]
    markdown = (Path(__file__).parents[1] / "src" / "resources" / "markdown" / "extensions" / "chart.md").read_text(
        encoding="utf-8"
    )

    assert props["options"]["type"] == "sunburst"
    assert props["options"]["data"]["value"]["label"] == "root"
    assert props["options"]["encode"] == {"value": "sum"}
    assert props["options"]["interaction"]["drillDown"]["breadCrumb"]["rootText"] == "root"
    assert props["options"]["interaction"]["drillDown"]["isFixedColor"] is True
    assert "<!-- demo:chart-gallery -->" in markdown
    assert "<!-- demo:chart-sunburst -->" not in markdown
