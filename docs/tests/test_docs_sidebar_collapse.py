"""Sidebar collapse chrome follows its persisted state in both locales."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any, cast

import pytest
from dash import Dash, dcc
from src.layouts.app.app_shell import chrome_labels
from src.layouts.app.root import configure_dash

from .component_helpers import component_props


def component_by_id(component, component_id):
    if getattr(component, "id", None) == component_id:
        return component
    children = getattr(component, "children", None)
    if not isinstance(children, list):
        children = [children] if children is not None else []
    for child in children:
        found = component_by_id(child, component_id)
        if found is not None:
            return found
    return None


def test_sidebar_collapse_uses_local_store_and_factory_icons():
    app = Dash(__name__)
    configure_dash(app)
    state = cast(Any, component_by_id(app.layout, "sidebar-collapse-state"))
    sider = cast(Any, component_by_id(app.layout, "sider"))
    trigger = cast(Any, component_by_id(app.layout, "sider-trigger"))

    assert isinstance(state, dcc.Store)
    assert component_props(state)["data"] is False
    assert component_props(state)["storage_type"] == "local"
    assert sider.collapsed is False
    assert trigger.shape == "default"
    assert trigger.type == "text"
    assert trigger.__dict__["aria-controls"] == "sidebar-menu"
    assert trigger.__dict__["aria-expanded"] == "true"
    assert trigger.icon.icon == "menu-fold-outlined"
    assert trigger.__dict__["aria-label"] == "收起菜单"

    toggle = next(item for item in app._callback_list if item["output"] == "sidebar-collapse-state.data")
    restore = next(item for item in app._callback_list if item["output"] == "sider.collapsed")
    assert toggle["inputs"] == [{"id": "sider-trigger", "property": "n_clicks"}]
    assert restore["inputs"] == [{"id": "sidebar-collapse-state", "property": "data"}]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_sidebar_collapse_icon_and_hint_follow_state_and_locale():
    app = Dash(__name__)
    configure_dash(app)
    script = next(source for source in app._inline_scripts if "menu-unfold-outlined" in source)
    source = """
        const fs = require('fs');
        const data = JSON.parse(fs.readFileSync(0, 'utf8'));
        global.window = {dash_clientside: {no_update: {noUpdate: true}}};
        eval(data.script);
        const fn = Object.values(window.dash_clientside._dashprivate_clientside_funcs)[0];
        process.stdout.write(JSON.stringify([
            fn(false, 'zh-cn', data.labels),
            fn(true, 'zh-cn', data.labels),
            fn(false, 'en-us', data.labels),
            fn(true, 'en-us', data.labels),
        ]));
    """
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603 - executes only this repository's test script
        [node, "-e", source],
        input=json.dumps({"script": script, "labels": chrome_labels()}),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    states = json.loads(result.stdout)
    assert [state[0]["props"]["icon"] for state in states] == [
        "menu-fold-outlined",
        "menu-unfold-outlined",
        "menu-fold-outlined",
        "menu-unfold-outlined",
    ]
    assert [state[1] for state in states] == ["收起菜单", "展开菜单", "Collapse menu", "Expand menu"]
    assert [state[2] for state in states] == [state[1] for state in states]
