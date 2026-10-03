import json
from pathlib import Path


def test_masonry_api_uses_generated_responsive_types():
    api_path = Path(__file__).resolve().parents[1] / "src/resources/generated/api.json"
    api = json.loads(api_path.read_text(encoding="utf-8"))
    gutter = next(prop for prop in api["components"]["Masonry"]["props"] if prop["property"] == "gutter")

    assert gutter["effective_default"] == "0"
    assert "MasonryGapType" in gutter["python_type"]
    assert "string" not in gutter["react_type"]
    assert "xxxl" not in gutter["react_type"]
