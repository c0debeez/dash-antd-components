import json
from pathlib import Path

import dash_antd_components as dac
import pytest


@pytest.mark.parametrize("data", [None, False, 0, "", [], {}, {"a/b~": [1, True, None, "text"]}])
def test_json_tree_preserves_json_roots(data):
    payload = json.loads(json.dumps(dac.JsonTree(data=data).to_plotly_json()))
    assert payload["type"] == "JsonTree"
    assert payload["namespace"] == "dash_antd_components"
    assert json.dumps(payload["props"]["data"]) == json.dumps(data)


def test_json_tree_requires_data_and_persists_only_expansion():
    metadata = json.loads(Path(dac.__file__).with_name("metadata.json").read_text())
    tree = next(entry for entry in metadata.values() if entry["displayName"] == "JsonTree")
    assert tree["props"]["data"]["required"] is True
    assert tree["persistedProps"] == ["expandedKeys"]
    assert {"expandIcon", "collapseIcon"} <= set(dac.JsonTree._children_props)
    assert {"eventData", "persistence", "persistence_type", "persisted_props"} <= set(
        dac.JsonTree(data=None)._prop_names
    )


def test_json_tree_serializes_controls_and_function_references():
    props = dict(
        data={"a/b~": [42]},
        rootName=False,
        size="small",
        bordered=False,
        height=320,
        indentWidth=16,
        showLine=False,
        showLineNumbers=True,
        showItemCount=False,
        showValueTypes=True,
        showQuotes=False,
        showKeyQuotes=True,
        sortKeys={"function": "tree.compare"},
        defaultExpandDepth=2,
        defaultExpandAll=False,
        expandedKeys=["", "/a~1b~0"],
        expandable=True,
        allExpanded=False,
        showToolbar=True,
        stickyHeader=True,
        searchable=True,
        searchValue="42",
        debounce=200,
        searchPlaceholder="Find",
        searchMode="filter",
        searchTarget="value",
        copyable=True,
        showCopyAll=False,
        showExpandAll=False,
        groupArraysAfterLength=False,
        collapseStringsAfterLength=False,
        maxDisplayLength=False,
        virtual=False,
        editable={"function": "tree.canEdit"},
        structuralEdits={"add": True, "remove": False, "rename": True, "reorder": False},
        highlightNode={"function": "tree.diff"},
        labels={"copy": "Copy value"},
        selectedPath=["a/b~", 0],
        events=["click", "expand", "collapse", "copy", "edit", "add", "remove", "rename", "reorder"],
        styles={"indentGuide": {"opacity": 0.5}},
        classNames={"typeBadge": "json-type", "highlight": "json-match"},
        persistence=True,
        persistence_type="session",
    )
    payload = json.loads(json.dumps(dac.JsonTree(**props).to_plotly_json()))
    assert payload["props"] == props
