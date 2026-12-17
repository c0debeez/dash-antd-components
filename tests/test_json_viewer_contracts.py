import json
from pathlib import Path

import pytest

import dash_antd_components as dac


@pytest.mark.parametrize("component", [dac.JsonTree, dac.JsonViewer])
def test_shared_json_display_props(component):
    props = {
        "data": {"a/b": [1, 2]},
        "maxHeight": 140,
        "copyIndent": 0,
        "highlightItems": {"/a~1b/0": "added", "/a~1b/1": "changed"},
        "expandedKeys": ["", "/a~1b"],
        "selectedPath": ["a/b", 0],
    }
    assert component(**props).to_plotly_json()["props"] == props


@pytest.mark.parametrize("data", [None, False, 0, -1.25, "", "null", [], {}, {"a/b~": [{"": True, ".": None}]}])
def test_json_viewer_preserves_json_roots(data):
    payload = json.loads(json.dumps(dac.JsonViewer(data=data).to_plotly_json()))
    assert payload["type"] == "JsonViewer"
    assert payload["namespace"] == "dash_antd_components"
    assert json.dumps(payload["props"]["data"]) == json.dumps(data)


def test_json_viewer_is_read_only_and_persists_only_expansion():
    metadata = json.loads(Path(dac.__file__).with_name("metadata.json").read_text(encoding="utf-8"))
    viewer = next(entry for entry in metadata.values() if entry["displayName"] == "JsonViewer")
    assert viewer["props"]["data"]["required"] is True
    assert viewer["persistedProps"] == ["expandedKeys"]
    props = set(dac.JsonViewer(data=None)._prop_names)
    assert {"eventData", "persistence", "persistence_type", "persisted_props"} <= props
    assert props.isdisjoint({"editable", "structuralEdits", "searchable"})


def test_json_viewer_serializes_display_controls_and_callback_state():
    props = {
        "data": {"a/b~": [42, "long text", None]},
        "rootName": False,
        "size": "small",
        "bordered": False,
        "height": 320,
        "maxHeight": 480,
        "indentWidth": 16,
        "showLine": False,
        "showLineNumbers": True,
        "showItemCount": False,
        "showValueTypes": True,
        "showQuotes": False,
        "showKeyQuotes": False,
        "sortKeys": {"function": "viewer.compare"},
        "defaultExpandDepth": 2,
        "defaultExpandAll": False,
        "expandedKeys": ["", "/a~1b~0"],
        "expandable": True,
        "allExpanded": False,
        "showExpandAll": True,
        "groupArraysAfterLength": False,
        "collapseStringsAfterLength": 5,
        "maxDisplayLength": False,
        "virtual": False,
        "copyable": True,
        "showCopyAll": False,
        "copyIndent": 4,
        "highlightItems": {"/a~1b~0/0": "added", "/a~1b~0/1": "changed", "/a~1b~0/2": "removed"},
        "selectedPath": ["a/b~", 0],
        "events": ["click", "expand", "collapse", "copy"],
        "styles": {"indentGuide": {"opacity": 0.5}},
        "classNames": {"typeBadge": "json-type", "highlight": "json-diff"},
        "persistence": True,
        "persistence_type": "session",
    }
    payload = json.loads(json.dumps(dac.JsonViewer(**props).to_plotly_json()))
    assert payload["props"] == props
