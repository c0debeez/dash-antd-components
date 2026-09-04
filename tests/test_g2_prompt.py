import asyncio
import inspect
import json
from pathlib import Path
from types import SimpleNamespace
from typing import cast

from dash_antd_components.prompts import g2
from docs.src.api.services.g2 import generate_g2_options, is_d3_format, normalize_g2_options
from docs.src.callbacks.extensions.g2 import format_g2_code
from docs.src.config import Settings
from docs.src.layouts.extensions.g2.layout import DEMOS as G2_DEMOS
from docs.src.layouts.extensions.g2.layout import OPENAI_CHART_PROMPT, OPENAI_PROMPT_SCENARIOS


class FakeChatCompletions:
    def __init__(self, output):
        self.output = output
        self.request = None

    async def create(self, **request):
        self.request = request
        content = json.dumps(self.output)
        message = SimpleNamespace(content=content)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def test_g2_system_prompt_targets_json_safe_dash_options():
    assert g2.system_prompt.startswith("# G2 图表生成规范")
    assert 7000 < len(g2.system_prompt) < 12000
    assert "dash_antd_components.G2(options=<result>)" in g2.system_prompt
    assert "Critical: Output Language Follows User Input" in g2.system_prompt
    assert "The language used in this prompt or in the examples" in g2.system_prompt
    assert "最新用户输入的主要语言" in g2.system_prompt
    assert "英文输入或明确要求英文时" in g2.system_prompt
    assert "`data` 中的展示文本、图例、X/Y 轴" in g2.system_prompt
    assert "`formatter` 只能是合法、语言无关的 D3 format" in g2.system_prompt
    assert "Critical: Preserve User Data and Intent" in g2.system_prompt
    assert "数值、类别、顺序、单位、精度" in g2.system_prompt
    assert "不伪造、删除或合并用户数据" in g2.system_prompt
    assert "Critical: Output One JSON Object Only" in g2.system_prompt
    assert "Critical: Use G2 v5 Spec Mode Only" in g2.system_prompt
    assert "Critical: Renderability Over Decoration" in g2.system_prompt
    assert "不猜测未注册组件" in g2.system_prompt
    assert "严禁生成 `encode.sequential`" in g2.system_prompt
    assert "能被 `JSON.stringify` 序列化" in g2.system_prompt
    assert "目录" in g2.system_prompt
    assert "目标与输入输出" in g2.system_prompt
    assert "Content Retrieval Service" not in g2.system_prompt
    assert "<g2_retrieval_context>" not in g2.system_prompt
    assert "自然语言与默认数据格式" in g2.system_prompt
    assert "优先使用内联记录数组" in g2.system_prompt
    assert "G2 Spec 结构" in g2.system_prompt
    assert "生成规则" in g2.system_prompt
    assert "合法 Mark" in g2.system_prompt
    assert "图表选择" in g2.system_prompt
    assert "语法示例" in g2.system_prompt
    assert "Dash 组件适配" in g2.system_prompt
    assert "生成流程" in g2.system_prompt
    assert "自检清单" in g2.system_prompt
    assert "G2 v5 Spec Mode" in g2.system_prompt
    assert "禁止输出 JavaScript/Python 函数" in g2.system_prompt
    assert "禁止 `encode.sequential`" in g2.system_prompt
    assert 'scale.color.type: "sequential"' in g2.system_prompt
    assert "formatter 字符串只能是合法 D3 format" in g2.system_prompt
    assert "`coordinate.type` 只能使用已注册" in g2.system_prompt
    assert "`coordinate.transform` 只允许已注册" in g2.system_prompt
    assert "明确禁止 `reflectX`、`reflectY`" in g2.system_prompt
    assert "使用 `scale.y.range: [0, 1]`" in g2.system_prompt
    assert '`shareLabel: "32%"`' in g2.system_prompt
    assert "`beeswarm`" in g2.system_prompt
    assert "`wordCloud`, `gauge`, `liquid`, `sunburst`" in g2.system_prompt
    assert "通过 `@antv/g2-extension-plot` 注册" in g2.system_prompt
    assert "层级根节点必须放在 `data.value` 中" in g2.system_prompt
    assert "禁止把层级根节点直接赋给 `data`" in g2.system_prompt
    assert "`padding` 只能是单个数字" in g2.system_prompt
    assert "不使用白色或近白色作为主要填充色" in g2.system_prompt
    assert '"transform": [{"type": "dodgeX"}]' in g2.system_prompt
    assert '"labelFormatter": ".1%"' in g2.system_prompt
    assert "`~s万`" in g2.system_prompt
    assert '`displayLabel: "品牌 32%"`' in g2.system_prompt
    assert "G2 Chart Generation Specification" not in g2.system_prompt
    assert "Default to an inline array of records" not in g2.system_prompt
    assert not hasattr(g2, "system_prompt_en")
    assert not hasattr(g2, "system_prompt_for")


def test_generate_g2_options_uses_explicit_async_openai_client():
    chat_completions = FakeChatCompletions(
        {
            "type": "line",
            "data": [{"month": "Jan", "value": 38}],
            "encode": {"x": "month", "y": "value"},
        }
    )
    client = SimpleNamespace(chat=SimpleNamespace(completions=chat_completions))
    options = asyncio.run(
        generate_g2_options(
            "Generate a monthly sales line chart",
            client,
            Settings(openai_model="test-model"),
        )
    )

    assert options["type"] == "line"
    request = chat_completions.request
    assert request["model"] == "test-model"
    assert request["messages"][0] == {"role": "system", "content": g2.system_prompt}
    assert request["messages"][1]["role"] == "system"
    assert request["messages"][1]["content"].startswith("Use these retrieved JSON-safe dac.G2 examples")
    assert "<g2_examples>" in request["messages"][1]["content"]
    assert request["messages"][2] == {"role": "user", "content": "Generate a monthly sales line chart"}
    assert request["response_format"] == {"type": "json_object"}
    assert request["extra_body"] == {"thinking": {"type": "disabled"}}


def test_generate_g2_options_uses_explicit_dependencies():
    service_source = inspect.getsource(generate_g2_options)

    assert "current_app" not in service_source
    assert "client: AsyncOpenAI" in service_source
    assert "settings: Settings" in service_source
    assert "await client.chat.completions.create" in service_source


def test_g2_generated_options_remove_invalid_formatters():
    options = normalize_g2_options(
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


def test_g2_generated_options_defer_semantic_text_colors_to_theme():
    options = normalize_g2_options(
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


def test_g2_generated_options_repair_sequential_encoding():
    options = normalize_g2_options(
        {
            "type": "cell",
            "encode": {"x": "weekday", "y": "period", "sequential": "tickets"},
            "scale": {"color": {"palette": "gnBu"}},
        }
    )

    assert options["encode"] == {"x": "weekday", "y": "period", "color": "tickets"}
    assert options["scale"]["color"] == {"palette": "gnBu", "type": "sequential"}


def test_g2_generated_options_remove_unusable_sequential_encoding():
    options = normalize_g2_options(
        {
            "type": "cell",
            "encode": {"x": "weekday", "y": "period", "sequential": True},
        }
    )

    assert options["encode"] == {"x": "weekday", "y": "period"}
    assert "scale" not in options


def test_g2_openai_demo_documents_server_side_generation():
    demo = next(item for item in G2_DEMOS if item.id == "g2-openai")
    layout = demo.layout()
    chinese_source = demo.python_source_for("zh-cn")
    english_source = demo.python_source_for("en-us")
    children = cast(list, layout.children)

    assert children[0].id == "g2-openai-scenario"
    assert children[0].value == "revenue-target"
    assert len(children[0].options) == 5
    assert children[1].id == "g2-openai-prompt"
    assert children[1].readOnly is False
    assert "自然语言、表格、列表或 JSON" in children[1].placeholder
    assert children[4].id == "g2-openai-result"
    assert children[3].children[1].id == "g2-openai-view-code"
    assert children[3].children[1].disabled is True
    assert children[3].children[1].icon.icon == "code-outlined"
    assert children[3].children[2].id == "g2-openai-message"
    assert children[5].id == "g2-openai-code"
    assert children[6].id == "g2-openai-code-modal"
    assert children[6].open is False
    assert children[6].children.id == "g2-openai-code-prism"
    assert children[6].children.copyable is True
    assert children[1].value == OPENAI_CHART_PROMPT
    assert len(OPENAI_PROMPT_SCENARIOS) == 5
    assert {scenario["zh-cn"]["label"] for scenario in OPENAI_PROMPT_SCENARIOS.values()} == {
        "渠道营收与目标",
        "用户增长趋势",
        "市场份额构成",
        "营销活动投入产出",
        "客服工单热力分布",
    }
    scenario_prompts = [localized["prompt"] for scenario in OPENAI_PROMPT_SCENARIOS.values() for localized in scenario.values()]
    assert all(
        term not in prompt.lower()
        for prompt in scenario_prompts
        for term in ("tooltip", "legend", "axis", "axes", "图例", "横轴", "纵轴")
    )
    assert "我想比较今年前四个月" in OPENAI_CHART_PROMPT
    assert "1 月线上 42" in OPENAI_CHART_PROMPT
    assert "分组柱状图" in OPENAI_CHART_PROMPT
    assert "平滑的目标折线" in OPENAI_CHART_PROMPT
    assert "根节点使用 view" not in OPENAI_CHART_PROMPT
    for source in (chinese_source, english_source):
        compile(source, "<g2-openai-example>", "exec")
        assert "from dash_antd_components.prompts.g2 import system_prompt" in source
        assert "from openai import AsyncOpenAI" in source
        assert "client = AsyncOpenAI()" in source
        assert "await client.chat.completions.create" in source
        assert "from docs.extensions import openai" not in source
        assert "from flask" not in source
        assert '{"role": "system", "content": system_prompt}' in source
        assert 'response_format={"type": "json_object"}' in source
        assert "generate_g2_options" not in source
        assert "stream=True" not in source
        assert "dac.G2(" in source
        assert "options=options" in source
        assert 'export={"format": "png", "filename": "g2-openai-chart"}' in source
        assert "dcc.Store" not in source
        assert "dac.Modal" not in source
        assert "dac.Prism" not in source
        assert 'id="g2-openai-view-code"' not in source
        assert "navigator.clipboard" not in source

    assert "我想比较今年前四个月" in chinese_source
    assert "生成图表" in chinese_source
    assert "Compare online, retail, and partner revenue" in english_source
    assert "Generate with OpenAI" in english_source
    assert "我想比较今年前四个月" not in english_source


def test_g2_openai_copy_code_is_valid_python_component_source():
    code = format_g2_code(
        {
            "type": "line",
            "data": [{"month": "一月", "value": 38, "target": None, "active": True}],
            "encode": {"x": "month", "y": "value"},
        }
    )

    assert code.startswith("dac.G2(\n    options={")
    assert "'target': None" in code
    assert "'active': True" in code
    assert 'export={"format": "png", "filename": "g2-openai-chart"}' in code
    assert code.endswith("\n")
    assert max(map(len, code.splitlines())) <= 88
    compile(code, "<copied-g2>", "eval")


def test_g2_openai_runtime_calls_generation_service():
    from docs.src.callbacks.extensions import g2 as g2_callbacks

    callback_source = inspect.getsource(g2_callbacks)

    assert "await generate_g2_options(" in callback_source
    assert "LLM_SIMULATED_DELAY_SECONDS" not in callback_source
    assert "time.sleep" not in callback_source
    assert 'LOGGER.exception("OpenAI failed to generate G2 options")' in callback_source
    assert 'State("g2-openai-prompt", "value")' in callback_source
    assert 'Output("g2-openai-generate", "loading")' in callback_source
    assert 'Output("g2-openai-code", "data")' in callback_source
    assert 'Input("g2-openai-view-code", "n_clicks")' in callback_source
    assert 'Input("g2-openai-code-modal", "n_cancel")' in callback_source
    assert 'Output("g2-openai-code-prism", "code")' in callback_source
    assert "navigator.clipboard" not in callback_source
    assert "g2-openai-status" not in callback_source


def test_g2_component_page_includes_openai_demo_directive():
    markdown = (Path(__file__).parents[1] / "docs" / "src" / "resources" / "markdown" / "extensions" / "g2.md").read_text(
        encoding="utf-8"
    )

    assert "<!-- demo:g2-openai -->" in markdown


def test_g2_component_page_includes_sunburst_demo():
    demo = next(item for item in G2_DEMOS if item.id == "g2-sunburst")
    props = demo.layout().to_plotly_json()["props"]
    markdown = (Path(__file__).parents[1] / "docs" / "src" / "resources" / "markdown" / "extensions" / "g2.md").read_text(
        encoding="utf-8"
    )

    assert props["options"]["type"] == "sunburst"
    assert props["options"]["data"]["value"]["label"] == "root"
    assert props["options"]["encode"] == {"value": "sum"}
    assert props["options"]["interaction"]["drillDown"]["breadCrumb"]["rootText"] == "root"
    assert props["options"]["interaction"]["drillDown"]["isFixedColor"] is True
    assert "<!-- demo:g2-sunburst -->" in markdown
