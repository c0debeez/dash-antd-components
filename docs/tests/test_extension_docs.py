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


def test_carousel_api_defaults_and_global_config_follow_antd():
    props = {prop["property"]: prop for prop in build_api_index()["components"]["Carousel"]["props"]}
    assert props["autoplaySpeed"]["effective_default"] == "3000"
    assert props["dotPlacement"]["effective_default"] == "'bottom'"
    assert props["dots"]["effective_default"] == "True"
    assert props["infinite"]["effective_default"] == "True"
    assert props["waitForAnimate"]["effective_default"] == "False"
    assert all(prop["global_config"] == "-" for prop in props.values())


def test_global_config_column_contains_only_config_provider_paths():
    for component in build_api_index()["components"].values():
        for prop in component["props"]:
            assert prop["global_config"] == "-" or prop["global_config"].startswith("ConfigProvider.")


def test_select_and_table_defaults_and_global_config_follow_antd():
    components = build_api_index()["components"]
    select = {prop["property"]: prop for prop in components["Select"]["props"]}
    table = {prop["property"]: prop for prop in components["Table"]["props"]}

    assert select["showSearch"]["effective_default"] == "mode in ('multiple', 'tags') ? True : False"
    assert select["showSearch"]["global_config"] == "ConfigProvider.select.showSearch"
    assert select["optionLabelProp"]["effective_default"] == "'children'"
    assert table["rowKey"]["effective_default"] == "'key'"
    assert table["rowKey"]["global_config"] == "ConfigProvider.table.rowKey"
    assert table["showSorterTooltip"]["effective_default"] == "{'target': 'full-header'}"


def test_modal_and_modal_confirm_keep_distinct_antd_defaults():
    components = build_api_index()["components"]
    modal = {prop["property"]: prop for prop in components["Modal"]["props"]}
    confirm = {prop["property"]: prop for prop in components["ModalConfirm"]["props"]}

    assert modal["closable"]["effective_default"] == "True"
    assert modal["width"]["effective_default"] == "520"
    assert confirm["closable"]["effective_default"] == "False"
    assert confirm["width"]["effective_default"] == "416"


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
