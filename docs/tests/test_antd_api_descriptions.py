import json
import re

from scripts.apply_antd_api_descriptions import replace_comment
from scripts.audit_antd_api import component_for_heading, parse_api
from src.config import GENERATED_PATH
from src.utils.docgen import build_api_index
from src.utils.i18n import catalog_messages, component_api_description


def test_official_api_description_snapshot_covers_carousel_arrows_in_both_languages():
    descriptions = json.loads((GENERATED_PATH / "antd-api-descriptions.json").read_text(encoding="utf-8"))
    assert descriptions["Carousel"]["arrows"] == {
        "zh-cn": "是否显示箭头",
        "en-us": "Whether to show switch arrows",
    }


def test_official_api_description_snapshot_only_contains_exposed_props():
    descriptions = json.loads((GENERATED_PATH / "antd-api-descriptions.json").read_text(encoding="utf-8"))
    components = build_api_index()["components"]
    for component, props in descriptions.items():
        exposed = {row["property"] for row in components[component]["props"]}
        assert props.keys() <= exposed
        assert all(item["zh-cn"] and item["en-us"] for item in props.values())


def test_generic_prop_comment_replacement_is_targeted():
    source = """    /** Ant Design arrows configuration. */
    arrows?: boolean;
    /** Ant Design autoplay configuration. */
    autoplay?: boolean;
"""
    updated = replace_comment(source, "arrows", "Ant Design arrows configuration.", "Whether to show arrows")
    assert "    /** Whether to show arrows */\n    arrows?: boolean;" in updated
    assert "Ant Design autoplay configuration." in updated


def test_parser_preserves_bilingual_api_descriptions():
    english = """## API

| Property | Description | Type | Default |
| --- | --- | --- | --- |
| arrows | Whether to show arrows | boolean | false |
"""
    result = parse_api(english, ("Carousel",))
    assert result["Carousel"]["arrows"]["Description"] == "Whether to show arrows"
    assert component_for_heading("Carousel", ("Carousel",)) == "Carousel"


def test_api_metadata_has_no_generic_ant_design_prop_descriptions():
    components = build_api_index()["components"]
    generic = [
        f"{name}.{row['property']}"
        for name, component in components.items()
        for row in component["props"]
        if re.fullmatch(r"Ant Design .+ configuration\.", row["description"])
    ]
    assert generic == []


def test_api_table_uses_the_bilingual_carousel_arrow_description():
    row = next(row for row in build_api_index()["components"]["Carousel"]["props"] if row["property"] == "arrows")
    assert row["effective_default"] == "False"
    assert component_api_description("Carousel", "arrows", row["description"], "zh-cn") == "是否显示箭头"
    assert component_api_description("Carousel", "arrows", row["description"], "en-us") == "Whether to show switch arrows"


def test_api_catalogs_have_no_generic_ant_design_descriptions():
    components = build_api_index()["components"]
    chinese = catalog_messages("zh-cn")
    english = catalog_messages("en-us")
    generic = []
    for name, component in components.items():
        for row in component["props"]:
            key = f"api.{name}.{row['property']}"
            if re.fullmatch(r"Ant Design .+ configuration\.", english.get(key, "")) or re.search(
                r"Ant(?: Design| 设计).{0,40}配置$", chinese.get(key, "")
            ):
                generic.append(key)
    assert generic == []
