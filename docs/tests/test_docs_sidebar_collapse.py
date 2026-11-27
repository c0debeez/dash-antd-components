"""Sidebar collapse chrome follows its persisted state in both locales."""

from __future__ import annotations

import json
import shutil
import subprocess
from typing import Any, cast

import pytest
from dash import Dash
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


def test_sidebar_persists_only_collapse_state_and_uses_factory_icons():
    app = Dash(__name__)
    configure_dash(app)
    state = cast(Any, component_by_id(app.layout, "sidebar-collapse-state"))
    sider = cast(Any, component_by_id(app.layout, "sider"))
    trigger = cast(Any, component_by_id(app.layout, "sider-trigger"))

    assert state is None
    assert sider.persistence is True
    assert sider.persisted_props == ["collapsed"]
    assert sider.persistence_type == "local"
    menu = cast(Any, component_by_id(app.layout, "sidebar-menu"))
    assert "persistence" not in component_props(menu)
    assert menu.openKeys == []
    assert sider.collapsed is False
    assert "shape" not in component_props(trigger)
    assert trigger.type == "text"
    assert trigger.__dict__["aria-controls"] == "sidebar-menu"
    assert trigger.__dict__["aria-expanded"] == "true"
    assert trigger.icon.icon == "menu-fold-outlined"
    assert trigger.__dict__["aria-label"] == "收起菜单"
    assert component_by_id(app.layout, "sider-tooltip") is None

    toggle = next(item for item in app._callback_list if item["inputs"] == [{"id": "sider-trigger", "property": "n_clicks"}])
    assert toggle["inputs"] == [{"id": "sider-trigger", "property": "n_clicks"}]
    assert toggle["no_output"] is True
    assert not any(item["output"] == "sider.collapsed" for item in app._callback_list)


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
    assert [state[2] for state in states] == ["true", "false", "true", "false"]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_sidebar_opens_only_one_parent_branch():
    app = Dash(__name__)
    configure_dash(app)
    script = next(source for source in app._inline_scripts if "function ancestorsOf" in source)
    source = """
        const fs = require('fs');
        const data = JSON.parse(fs.readFileSync(0, 'utf8'));
        const updates = [];
        global.window = {dash_clientside: {
            no_update: null, callback_context: {triggered: []},
            set_props: (id, props) => updates.push(props.openKeys)
        }};
        global.dash_clientside = window.dash_clientside;
        eval(data.script);
        const fn = Object.values(dash_clientside._dashprivate_clientside_funcs)[0];
        const items = [
            {key: 'overview'},
            {key: 'general', children: [{key: 'button'}]},
            {key: 'entry', children: [{key: 'form'}]},
            {key: 'nested', children: [{key: 'child', children: [{key: 'leaf'}]}]}
        ];
        const run = (route, collapsed, openKeys, trigger) => {
            updates.length = 0;
            dash_clientside.callback_context.triggered = [{prop_id: trigger}];
            const result = fn(route, collapsed, openKeys, items);
            return {result, updates: [...updates]};
        };
        process.stdout.write(JSON.stringify([
            run({key: 'form'}, false, ['general'], 'route.data'),
            run({key: 'form'}, false, ['entry', 'general'], 'sidebar-menu.openKeys'),
            run({key: 'form'}, false, [], 'sidebar-menu.openKeys'),
            run({key: 'overview'}, false, ['entry'], 'route.data'),
            run({key: 'form'}, true, ['general'], 'route.data'),
            run({key: 'form'}, false, ['general'], 'sider.collapsed'),
            run({key: 'form'}, false, ['entry'], 'sidebar-menu.openKeys'),
            run({key: 'leaf'}, false, ['general'], 'route.data'),
            run({kind: 'openapi'}, false, ['entry'], 'route.data')
        ]));
    """
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603 - executes only this repository's test script
        [node, "-e", source],
        input=json.dumps({"script": script}),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    states = json.loads(result.stdout)
    assert [state["updates"] for state in states] == [
        [["entry"]],
        [["general"]],
        [],
        [[]],
        [],
        [["entry"]],
        [],
        [["nested", "child"]],
        [[]],
    ]
    assert states[0]["result"][:2] == ["form", ["form"]]
    assert states[-1]["result"][:2] == ["", []]
