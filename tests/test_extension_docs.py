import ast
import importlib
import json
import re
from pathlib import Path

import pytest
from dash import Dash
from plotly.utils import PlotlyJSONEncoder

import dash_antd_components as dac
from docs.src.utils.docgen import API_OMITTED_PROPS, INTERNAL_PROPS, build_api_index
from docs.src.utils.i18n import component_api_description


@pytest.mark.parametrize(
    ("name", "module", "count"),
    [
        ("G6", "g6", 4),
        ("X6", "x6", 3),
    ],
)
def test_extension_documentation_matches_generated_api_and_locales(name, module, count):
    root = Path(__file__).parents[1] / "docs/src/resources"
    page = module.replace("_", "-")
    markdown = (root / f"markdown/extensions/{page}.md").read_text()
    api = json.loads((root / "generated/api.json").read_text())["components"][name]
    component = getattr(dac, name)()
    assert api["page"] == page
    documented = set(component._prop_names) - API_OMITTED_PROPS - INTERNAL_PROPS - {"aria-*", "data-*"}
    assert {prop["property"] for prop in api["props"]} == documented
    for prop in api["props"]:
        if prop["category"] != "component":
            continue
        zh = component_api_description(name, prop["property"], prop["description"], "zh-cn")
        en = component_api_description(name, prop["property"], prop["description"], "en-us")
        assert re.search(r"[\u3400-\u9fff]", zh), (name, prop["property"], zh)
        assert en and not re.search(r"[\u3400-\u9fff]", en), (name, prop["property"], en)
    demos = importlib.import_module(f"docs.src.layouts.extensions.{module}.layout").DEMOS
    assert len(demos) == count
    assert set(re.findall(r"<!-- demo:([^ ]+) -->", markdown)) == {demo.id for demo in demos}
    Dash(__name__)
    for demo in demos:
        for locale in ("zh-cn", "en-us"):
            assert demo.layout_for(locale) is not None
            assert demo.title_for(locale)
            assert demo.description_for(locale)
        ast.parse(demo.python_source_for(locale))


def test_l7_documentation_uses_single_api_page_with_focused_examples():
    from docs.src.layouts.registry import page_demos
    from docs.src.utils.catalog import PAGES_BY_KEY

    assert not [page for page in PAGES_BY_KEY.values() if page.parent == "l7"]
    assert PAGES_BY_KEY["l7"].components == ("L7",)
    assert tuple(demo.id for demo in page_demos("l7")) == (
        "l7-configured-map",
        "l7-scene-control",
        "l7-events",
        "l7-base-layers",
    )


def test_l7_documentation_renders_right_anchor_and_stable_sections():
    from docs.src.utils.renderer import DOCUMENT_ANCHORS, render_document

    section_ids = [section for section, _ in DOCUMENT_ANCHORS["l7"]["zh-cn"]]
    document = render_document("l7", lambda path: path)
    rendered = json.dumps(document, cls=PlotlyJSONEncoder, ensure_ascii=False)

    assert '"targetContainer": "#usage-content-scroll"' in rendered
    for section_id in section_ids:
        assert f'"id": "{section_id}"' in rendered
        assert f'"href": "#{section_id}"' in rendered


def test_l7_documentation_renders_all_examples_inline():
    from docs.src.utils.renderer import render_document

    document = render_document("l7", lambda path: path)

    def count_l7(node):
        if isinstance(node, dict):
            current = int(node.get("type") == "L7" and node.get("namespace") == "dash_antd_components")
            return current + sum(count_l7(value) for value in node.values())
        if isinstance(node, list):
            return sum(count_l7(value) for value in node)
        return 0

    assert count_l7(document) == 4


def test_l7_raster_demos_disable_webgl_multisampling():
    from docs.src.layouts.extensions.l7.layout import DEMOS

    Dash(__name__)
    rendered = json.dumps([demo.layout_for("zh-cn") for demo in DEMOS], cls=PlotlyJSONEncoder)
    assert rendered.count('"antialias": false') == 4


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
        ("G2", {"options": "{}", "config": "{}", "responsive": "'auto'", "clear_on_unhover": "False"}),
        (
            "S2",
            {"options": "{}", "sheetType": "'pivot'", "themeCfg": "{}", "clear_on_unhover": "False"},
        ),
        (
            "G6",
            {
                "data": "{'nodes': [], 'edges': [], 'combos': []}",
                "options": "{}",
                "responsive": "True",
                "clear_on_unhover": "False",
            },
        ),
        (
            "X6",
            {
                "data": "{'cells': []}",
                "options": "{}",
                "plugins": (
                    "{'selection': True, 'history': True, 'keyboard': True, "
                    "'snapline': True, 'transform': False, 'clipboard': False}"
                ),
                "editable": "True",
                "toolbar": "True",
                "responsive": "True",
                "autoFit": "'fit'",
                "clear_on_unhover": "False",
            },
        ),
        (
            "L7",
            {
                "map": "{'type': 'Map'}",
                "layers": "[]",
                "options": "{}",
                "images": "{}",
                "controls": "['zoom', 'scale', 'fullscreen']",
                "responsive": "True",
                "clear_on_unhover": "False",
            },
        ),
    ],
)
def test_visualization_extension_api_defaults_match_runtime(name, expected):
    props = {prop["property"]: prop["effective_default"] for prop in build_api_index()["components"][name]["props"]}

    assert {property_name: props[property_name] for property_name in expected} == expected
