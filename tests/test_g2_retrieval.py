import json
from pathlib import Path

from fastapi.testclient import TestClient

from docs import create_app
from docs.src.api.services.g2_retrieval import load_g2_index, search_g2_examples

ROOT = Path(__file__).parents[1]
CORPUS_PATH = ROOT / "docs" / "src" / "resources" / "g2" / "examples.json"
RUNTIME_KEYS = {"canvas", "container", "createCanvas", "lib", "plugins", "renderer"}


def nested_values(value):
    yield value
    if isinstance(value, dict):
        for child in value.values():
            yield from nested_values(child)
    elif isinstance(value, list):
        for child in value:
            yield from nested_values(child)


def test_generated_g2_corpus_contains_json_safe_dash_options():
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


def test_local_g2_retrieval_ranks_chart_intent_without_network():
    load_g2_index.cache_clear()

    donut = search_g2_examples("展示各品牌市场份额的环形图", 3)
    heatmap = search_g2_examples("客服工单热力分布", 3)
    sankey = search_g2_examples("展示访问到付费的桑基图", 3)

    assert donut[0]["options"]["coordinate"]["type"] == "theta"
    assert heatmap[0]["options"]["type"] == "cell"
    assert sankey[0]["options"]["type"] == "sankey"
    assert all(0 < result["score"] <= 1 for result in donut + heatmap + sankey)


def test_g2_retrieval_api_returns_ranked_options():
    with TestClient(create_app({"TESTING": True})) as client:
        response = client.get("/api/g2/examples", params={"q": "折线图", "limit": 2})

    assert response.status_code == 200
    payload = response.json()
    assert payload["query"] == "折线图"
    assert payload["count"] == 2
    assert len(payload["results"]) == 2
    assert "options" in payload["results"][0]
