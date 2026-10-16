import re

import pytest
from src.utils.docgen import build_api_index
from src.utils.i18n import component_api_description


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


def test_dnd_api_events_and_defaults_match_runtime():
    components = build_api_index()["components"]
    provider = {prop["property"]: prop for prop in components["DragDropProvider"]["props"]}

    assert provider["eventTypes"]["effective_default"] == "['dragEnd']"
    assert provider["dragMoveThrottle"]["effective_default"] == "50"
    assert (
        "Literal['beforeDragStart', 'collision', 'dragStart', 'dragMove', 'dragOver', 'dragEnd']"
        in provider["eventTypes"]["python_type"]
    )
    assert "Defaults to dragEnd only" in provider["eventTypes"]["description"]
    for component_name in ("Draggable", "Droppable", "Sortable", "DragOverlay"):
        props = {prop["property"]: prop for prop in components[component_name]["props"]}
        assert props["tag"]["effective_default"] == "'div'"
    for component_name in ("Draggable", "Droppable", "Sortable", "DragOverlay"):
        props = {prop["property"]: prop for prop in components[component_name]["props"]}
        assert props["disabled"]["effective_default"] == "False"
    assert {prop["property"]: prop for prop in components["Sortable"]["props"]}["handleAriaLabel"][
        "effective_default"
    ] == "'Drag item'"
