"""Prefer DAC typography and layout for ordinary documentation content."""

import ast
from pathlib import Path

import pytest
from src.layouts.app.overview import overview_code
from src.utils.renderer import document_layout

import dash_antd_components as dac

from .component_helpers import component_props

ROOT = Path(__file__).parents[1] / "src"


@pytest.mark.parametrize(
    "source",
    [
        "layouts/openapi.py",
        "layouts/layout/divider/layout.py",
        "layouts/layout/flex/layout.py",
        "layouts/layout/space/layout.py",
        "layouts/layout/splitter/layout.py",
        "layouts/data_display/card/layout.py",
        "layouts/data_display/collapse/layout.py",
        "layouts/data_display/empty/layout.py",
        "layouts/data_display/timeline/layout.py",
        "layouts/data_entry/slider/layout.py",
        "callbacks/data_display/empty.py",
    ],
)
def test_ordinary_documentation_prose_uses_dac_typography(source):
    tree = ast.parse((ROOT / source).read_text())
    native_prose = {"P", "H1", "H2", "H3", "H4", "H5", "H6", "Strong"}
    assert not [
        node.lineno
        for node in ast.walk(tree)
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Attribute)
        and isinstance(node.func.value, ast.Name)
        and node.func.value.id == "html"
        and node.func.attr in native_prose
    ]


def test_document_layout_uses_flex_without_replacing_semantic_anchor_aside():
    body = dac.Text("Content")
    simple = document_layout([body], [])
    assert isinstance(simple, dac.Flex)
    assert simple.vertical is True
    assert simple.gap == 24
    anchored = document_layout([body], [{"key": "api", "title": "API", "href": "#api"}])
    assert isinstance(anchored, dac.Flex)
    columns = component_props(anchored)["children"]
    assert isinstance(columns[0], dac.Flex)
    assert component_props(columns[1])["children"].to_plotly_json()["type"] == "Aside"


def test_code_panel_uses_flex_and_text():
    panel = overview_code("Python", "print('hello')", language="python")
    assert isinstance(panel, dac.Flex)
    children = component_props(panel)["children"]
    assert isinstance(children[0], dac.Text)
    assert isinstance(children[1], dac.Highlight)
