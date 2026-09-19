import re

import pytest

from docs.src.utils.docgen import build_api_index
from docs.src.utils.i18n import component_api_description


def test_all_component_api_descriptions_are_localized_to_chinese():
    for component_name, component in build_api_index()["components"].items():
        for prop in component["props"]:
            description = component_api_description(
                component_name,
                prop["property"],
                prop["description"],
                "zh-cn",
            )
            assert re.search(r"[\u3400-\u9fff]", description), (component_name, prop["property"], description)


@pytest.mark.parametrize(
    ("name", "expected"),
    [
        ("Chart", {"options": "{}", "responsive": "'auto'"}),
        (
            "Sheet",
            {"options": "{}", "sheetType": "'pivot'", "themeCfg": "{}"},
        ),
    ],
)
def test_visualization_extension_api_defaults_match_runtime(name, expected):
    props = {prop["property"]: prop["effective_default"] for prop in build_api_index()["components"][name]["props"]}

    assert {property_name: props[property_name] for property_name in expected} == expected
