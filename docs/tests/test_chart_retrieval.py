import json
from pathlib import Path

from fastapi.testclient import TestClient
from src.api.services.chart_retrieval import load_chart_index, search_chart_examples
from src.config import CHART_REFERENCES_PATH

from dash_antd_components.validators.chart import validate_options
from src import create_app

ROOT = Path(__file__).parents[1]
CORPUS_PATH = ROOT / "src" / "resources" / "chart" / "examples.json"
RUNTIME_KEYS = {"canvas", "container", "createCanvas", "lib", "plugins", "renderer"}


def nested_values(value):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from nested_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from nested_values(child)


def test_generated_chart_corpus_contains_json_safe_dash_options():
    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))

    assert payload["documentCount"] == 182
    assert payload["exampleCount"] >= 130
    assert payload["exampleCount"] == len(payload["examples"])
    assert {"interval", "line", "point", "cell", "sankey", "sunburst"} <= {
        example["options"]["type"] for example in payload["examples"]
    }
    for example in payload["examples"]:
        assert RUNTIME_KEYS.isdisjoint(example["options"])
        assert example["retrieveQueries"]
        assert all(not callable(value) for value in nested_values(example["options"]))


def test_local_chart_retrieval_ranks_chart_intent_without_network():
    load_chart_index.cache_clear()

    donut = search_chart_examples("展示各品牌市场份额的环形图", 3)
    heatmap = search_chart_examples("客服工单热力分布", 3)
    sankey = search_chart_examples("展示访问到付费的桑基图", 3)

    assert donut[0]["options"]["coordinate"]["type"] == "theta"
    assert heatmap[0]["options"]["type"] == "cell"
    assert sankey[0]["options"]["type"] == "sankey"
    assert all(0 < result["score"] <= 1 for result in donut + heatmap + sankey)


def test_treemap_and_bubble_queries_find_renderable_references():
    load_chart_index.cache_clear()
    for query, reference_id in (
        ("矩形树图", "dac-reference-treemap"),
        ("treemap", "dac-reference-treemap"),
        ("气泡图", "dac-reference-bubble"),
        ("bubble chart", "dac-reference-bubble"),
    ):
        reference = search_chart_examples(query, 1)[0]
        assert reference["id"] == reference_id
        assert validate_options(reference["options"]) == []

    treemap = search_chart_examples("treemap", 1)[0]["options"]
    assert treemap["encode"] == {"value": "value"}
    assert treemap["style"]["labelFill"] == "#fff"

    bubble = search_chart_examples("bubble chart", 1)[0]["options"]
    assert bubble["encode"]["shape"] == "point"
    assert bubble["legend"]["size"] is False
    assert bubble["scale"]["size"]["range"] == [10, 28]


def test_maintained_references_are_indexed_without_replacing_generated_examples():
    generated = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))["examples"]
    maintained = json.loads(CHART_REFERENCES_PATH.read_text(encoding="utf-8"))["examples"]
    documents = load_chart_index().documents
    ids = [document.example["id"] for document in documents]
    assert len(ids) == len(set(ids)) == len(generated) + len(maintained)
    for example in maintained:
        assert example["id"] in ids
        assert example["useCases"]
        assert RUNTIME_KEYS.isdisjoint(example["options"])


def test_retrieval_finds_combination_structure_from_bilingual_natural_language():
    queries = [
        "质量问题帕累托分析",
        "Pareto chart with counts and cumulative percentage",
        "分析本月500条质量问题的主要原因，用柱形表示每类问题数量，叠加一条累计到100%的折线",
    ]
    for query in queries:
        assert search_chart_examples(query, 1)[0]["id"] == "dac-reference-pareto"


def test_line_point_corpus_examples_keep_marker_borders_in_series_color():
    payload = json.loads(CORPUS_PATH.read_text(encoding="utf-8"))
    payload["examples"].extend(json.loads(CHART_REFERENCES_PATH.read_text(encoding="utf-8"))["examples"])
    matched = 0
    for example in payload["examples"]:
        for view in nested_values(example["options"]):
            if not isinstance(view, dict) or not isinstance(view.get("children"), list):
                continue
            lines = [mark for mark in view["children"] if mark.get("type") == "line"]
            points = [mark for mark in view["children"] if mark.get("type") == "point"]
            for line in lines:
                line_encode = {**view.get("encode", {}), **line.get("encode", {})}
                for point in points:
                    point_encode = {**view.get("encode", {}), **point.get("encode", {})}
                    if any(line_encode.get(key) != point_encode.get(key) for key in ("x", "y", "color")):
                        continue
                    matched += 1
                    line_stroke = line.get("style", {}).get("stroke")
                    point_stroke = point.get("style", {}).get("stroke")
                    assert point_stroke == line_stroke, example["id"]
    assert matched >= 2


def test_chart_retrieval_api_returns_ranked_options():
    with TestClient(create_app({"TESTING": True})) as client:
        response = client.get("/api/chart/examples", params={"q": "折线图", "limit": 2})

    assert response.status_code == 200
    payload = response.json()
    assert payload["query"] == "折线图"
    assert payload["count"] == 2
    assert len(payload["results"]) == 2
    assert "options" in payload["results"][0]
