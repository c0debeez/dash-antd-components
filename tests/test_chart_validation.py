import asyncio
import copy
import json
from pathlib import Path
from types import SimpleNamespace

import pytest

from dash_antd_components.prompts.chart import system_prompt
from dash_antd_components.validators.chart import validate_options
from docs.src.api.services.chart import generate_chart_options, normalize_chart_options
from docs.src.api.services.chart_retrieval import format_chart_retrieval_context, search_chart_examples
from docs.src.config import Settings


def chart():
    return {"type": "line", "data": [{"x": "一月", "y": 3}], "encode": {"x": "x", "y": "y"}}


def test_clean_preserves_chart_validator_source():
    root = Path(__file__).parents[1]
    clean = json.loads((root / "package.json").read_text(encoding="utf-8"))["scripts"]["clean"]

    assert (root / "dash_antd_components/validators/chart.py").is_file()
    assert "find dash_antd_components -maxdepth 1 -type f" in clean


@pytest.mark.parametrize(
    "changes",
    [
        {"type": "bogus"},
        {"type": []},
        {"coordinate": {"type": []}},
        {"coordinate": {"type": "reflectY"}},
        {"coordinate": {"transform": [{"type": "reflectX"}]}},
        {"encode": {"sequential": "y"}},
        {"encode": {"x": "missing"}},
        {"encode": {"y": {"type": "field", "value": "absent"}}},
        {"axes": {}},
        {"labels": {}},
        {"padding": [10, 20]},
        {"children": {}},
        {"tooltip": {"items": [{"valueFormatter": "~s万"}]}},
        {"tooltip": {"items": [{"valueFormatter": {"function": "arbitrary"}}]}},
        {"style": {"fill": {"function": "arbitrary"}}},
        {"data": [{"x": "A", "y": float("nan")}]},
    ],
)
def test_invalid_generated_options_report_errors_without_mutation(changes):
    options = {**chart(), **changes}
    original = copy.deepcopy(options)
    assert validate_options(options)
    assert json.dumps(options) == json.dumps(original)


def test_validation_accepts_constants_inheritance_and_transformed_data():
    options = {
        "type": "view",
        "data": chart()["data"],
        "children": [
            {"type": "line", "encode": {"x": "x", "y": "y"}},
            {"type": "point", "encode": {"x": {"type": "constant", "value": "A"}, "y": 5}},
            {"type": "line", "data": {"value": [], "transform": [{"type": "fold"}]}, "encode": {"x": "key", "y": "value"}},
        ],
    }
    assert validate_options(options) == []


def test_business_data_is_never_interpreted_as_configuration():
    data = [
        {
            "x": "A",
            "y": 1,
            "valueFormatter": "business text",
            "type": "treemap",
            "encode": {"sequential": "not a channel"},
            "labels": [{"fill": "red"}],
            "function": "not executable",
        }
    ]
    options = {**chart(), "data": data}
    assert validate_options(options) == []
    assert normalize_chart_options(options)["data"] == data
    assert normalize_chart_options(options)["data"] is not data


class Completions:
    def __init__(self, responses):
        self.responses = iter(responses)
        self.requests = []

    async def create(self, **request):
        self.requests.append(copy.deepcopy(request))
        response = next(self.responses)
        if isinstance(response, Exception):
            raise response
        return SimpleNamespace(
            choices=[SimpleNamespace(finish_reason="stop", message=SimpleNamespace(content=response, refusal=None))]
        )


def generate(responses, prompt="生成折线图"):
    completions = Completions(responses)
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    return completions, generate_chart_options(prompt, client, Settings(openai_model="test", chart_retrieval_top_k=0))


@pytest.mark.parametrize("prompt", ["生成折线图", "Generate a line chart"])
def test_generation_repairs_once_and_preserves_original_prompt(prompt):
    completions, result = generate([json.dumps({"type": "invalid"}), json.dumps(chart())], prompt)
    assert asyncio.run(result) == chart()
    assert len(completions.requests) == 2
    messages = completions.requests[-1]["messages"]
    assert messages[0]["content"] == system_prompt
    assert messages[1] == {"role": "user", "content": prompt}
    assert "options.type" in messages[-1]["content"]
    assert "Preserve" in messages[-1]["content"]


def test_generation_repair_is_bounded():
    completions, result = generate(["not json", '{"type":"invalid"}'])
    with pytest.raises(ValueError, match="after one repair"):
        asyncio.run(result)
    assert len(completions.requests) == 2


def test_generation_normalizes_structural_radar_layout_before_validation():
    radar = {
        "type": "area",
        "data": [{"item": "Design", "score": 80}],
        "encode": {"x": "item", "y": "score"},
        "coordinate": {"type": "polar", "outerRadius": 1},
        "axis": {"x": {"title": "Capability", "labelFill": "#333"}},
    }
    completions, result = generate([json.dumps(radar)])

    options = asyncio.run(result)

    assert len(completions.requests) == 1
    assert options["coordinate"]["outerRadius"] == 0.8
    assert options["axis"]["x"]["title"] is False
    assert "labelFill" not in options["axis"]["x"]


def test_transport_errors_do_not_trigger_a_repair():
    completions, result = generate([RuntimeError("provider unavailable")])
    with pytest.raises(RuntimeError):
        asyncio.run(result)
    assert len(completions.requests) == 1


def test_retrieval_context_is_bounded_deduplicated_and_structurally_checked():
    example = search_chart_examples("帕累托图", 1)[0]
    context = format_chart_retrieval_context([example, example])
    payload = context.split("<chart_examples>")[1].split("</chart_examples>")[0]
    assert len(json.loads(payload)) == 1
    assert format_chart_retrieval_context([example], max_chars=10) == ""
    assert format_chart_retrieval_context([{**example, "options": {"type": "invalid"}}]) == ""
    assert format_chart_retrieval_context([]) == ""


def test_prompt_is_standalone_and_does_not_silently_truncate_data():
    assert "本提示词可独立使用" in system_prompt
    assert "仅引用本提示词不会自动执行检索" in system_prompt
    assert "普通内联数据不超过 100 条" not in system_prompt
    assert "服务端会清理" not in system_prompt
    assert "只有用户明确允许" in system_prompt


def test_tooltip_fields_are_not_channels_and_stack_normalization_is_explicit():
    invalid = {
        "type": "area",
        "data": [{"quarter": "Q1", "source": "搜索", "share": 42}],
        "encode": {"x": "quarter", "y": "share", "color": "source"},
        "transform": [{"type": "stackY", "normalize": True}],
        "scale": {"y": {"domain": [0, 1], "formatter": ".0%"}},
        "tooltip": {"items": [{"channel": "share"}]},
        "legend": {"color": {"items": []}},
    }
    errors = validate_options(invalid)
    assert any("normalizeY" in error for error in errors)
    assert any("labelFormatter" in error for error in errors)
    assert any(".channel" in error for error in errors)
    assert any("legend.color.items" in error for error in errors)


def test_normalized_stack_uses_individual_share_instead_of_cumulative_boundary():
    options = {
        **chart(),
        "transform": [{"type": "stackY"}, {"type": "normalizeY"}],
        "tooltip": {"items": [{"channel": "y", "name": "占比", "valueFormatter": ".0%"}]},
    }
    assert any("use y0" in error for error in validate_options(options))
    options["tooltip"]["items"][0]["channel"] = "y0"
    assert validate_options(options) == []
    options["tooltip"]["items"] = [{"field": "y", "valueFormatter": ".0%"}]
    assert any("raw data is not normalized" in error for error in validate_options(options))


@pytest.mark.parametrize(
    "item",
    [
        {"name": "Revenue"},
        {"field": "y", "channel": "y"},
        {"field": "y", "formatter": ".1f"},
    ],
)
def test_tooltip_rejects_missing_ambiguous_or_ignored_value_configuration(item):
    assert validate_options({**chart(), "tooltip": {"items": [item]}})


@pytest.mark.parametrize("item", ["missing", None, 42])
def test_tooltip_rejects_unbound_items(item):
    assert validate_options({**chart(), "tooltip": {"items": [item]}})


@pytest.mark.parametrize("item", ["y", {"name": "Baseline", "value": 0}, {"name": "Status", "value": "Ready"}])
def test_tooltip_accepts_field_shorthand_and_explicit_values(item):
    assert validate_options({**chart(), "tooltip": {"items": [item]}}) == []


@pytest.mark.parametrize("reference_id", ["dac-reference-channel-target", "dac-reference-normalized-area"])
def test_generation_repairs_reported_tooltip_and_stack_errors(reference_id):
    from pathlib import Path

    references = json.loads((Path(__file__).parents[1] / "docs/src/resources/chart/references.json").read_text())
    valid = next(item["options"] for item in references["examples"] if item["id"] == reference_id)
    invalid = copy.deepcopy(valid)
    if invalid["type"] == "view":
        for mark in invalid["children"]:
            if mark.get("tooltip"):
                item = mark["tooltip"]["items"][0]
                item["channel"] = item.pop("field")
    else:
        invalid["transform"] = [{"type": "stackY", "normalize": True}]
        invalid["tooltip"]["items"][0]["channel"] = "y"
    completions, result = generate([json.dumps(invalid), json.dumps(valid)])
    assert asyncio.run(result) == valid
    assert len(completions.requests) == 2
