"""Keep local navigation projections aligned with their Python layout builders."""

import json
import shutil
import subprocess

import pytest
from dash import Dash
from src.callbacks.app.routing import resolve_route
from src.layouts.app.app_shell import (
    breadcrumb,
    chrome_labels,
    direction_switch_icon,
    navigation_index,
    search_items,
    sidebar_labels,
    theme_menu,
)
from src.layouts.data_display.listy.layout import virtual_items
from src.layouts.data_display.table.layout import virtual_rows
from src.utils.catalog import PAGES
from src.utils.clientside_source import bundled_clientside_script
from src.utils.i18n import localize_component, text
from src.utils.locale_patch import serialized_tree
from src.utils.renderer import render_document_json


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_initial_route_markers_are_document_local_and_not_reused():
    script = """
const fs = require('fs');
const assert = require('node:assert/strict');
const source = JSON.parse(fs.readFileSync(0, 'utf8'));
const index = {base: '/', pages: {form: {}, button: {}}, demos: {'form-basic': 'form'}};
function load() {
    global.window = {dash_clientside: {no_update: 'NO_UPDATE', callback_context: {triggered: []}}};
    eval(source);
    return window.dash_clientside.docs.parseRoute;
}
const route = load();
const first = route('/components/form', '', index, {kind: 'overview', key: null})[0];
assert.deepEqual(first, {kind: 'component', key: 'form', initial_path: '/components/form'});
assert.equal(route('/components/form', '', index, first)[0], 'NO_UPDATE');
assert.deepEqual(route('/components/button', '', index, first)[0], {kind: 'component', key: 'button'});
assert.deepEqual(route('/components/form', '', index, {kind: 'component', key: 'button'})[0], {kind: 'component', key: 'form'});
assert.deepEqual(load()('/', '', index, null)[0], {kind: 'overview', key: null, initial_path: '/'});
assert.deepEqual(load()('/components', '#form-basic', index, null)[0],
    {kind: 'component', key: 'form', initial_path: '/components'});
const missing = load();
const firstMissing = missing('/docs', '', index, null)[0];
assert.equal(firstMissing.pathname, '/docs');
assert.equal(missing('/docs', '', index, firstMissing)[0], 'NO_UPDATE');
assert.equal(firstMissing.kind, 'not-found');
assert.deepEqual(load()('/docs', '', {...index, api_docs_enabled: true}, null)[0],
    {kind: 'openapi', key: 'openapi', initial_path: '/docs'});
assert.equal(load()('/service/docs', '', {...index, base: '/service/'}, null)[0].kind, 'not-found');
assert.equal(load()('/service/docs', '', {...index, base: '/service/', api_docs_enabled: true}, null)[0].kind, 'openapi');
const nextMissing = missing('/missing', '', index, firstMissing)[0];
assert.equal(nextMissing.pathname, '/missing');
assert.equal(nextMissing.kind, 'not-found');
assert.equal(load()('/wrong/components/form', '', index, null)[0].kind, 'not-found');
assert.equal(load()('/components/nested/form', '', index, null)[0].kind, 'not-found');
assert.equal(load()('/docs/', '', {...index, base: '/docs/'}, null)[0].kind, 'overview');
"""
    node = shutil.which("node")
    assert node is not None
    subprocess.run(  # noqa: S603 - repository-owned JavaScript.
        [node, "-e", script],
        input=json.dumps(bundled_clientside_script("navigation.js")),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_clientside_chrome_matches_python_layout_builders():
    app = Dash(__name__)
    index = navigation_index(app)
    nested_page = next((page for page in PAGES if page.parent), PAGES[0])
    demo_id, demo_page = next(iter(index["demos"].items()))
    payload = {
        "script": bundled_clientside_script("navigation.js"),
        "index": index,
        "labels": sidebar_labels(app),
        "chrome": chrome_labels(),
        "menu": serialized_tree(theme_menu()),
        "icon": serialized_tree(direction_switch_icon()),
        "searchItems": serialized_tree(search_items(app)),
        "nestedPage": nested_page.key,
        "demoId": demo_id,
    }
    script = """
        const fs = require('fs');
        const data = JSON.parse(fs.readFileSync(0, 'utf8'));
        const noUpdate = {noUpdate: true};
        global.window = {dash_clientside: {callback_context: {triggered: []}}};
        eval(data.script);
        window.dash_clientside.no_update = noUpdate;
        const chrome = window.dash_clientside.docs;
        const route = (path, hash, triggered, previousRoute) => {
            window.dash_clientside.callback_context.triggered = triggered || [];
            return chrome.parseRoute(path, hash, data.index, previousRoute);
        };
        const result = {
            home: route('/', ''),
            component: route('/components/button', ''),
            sameComponent: route('/components/button', '', [], {kind: 'component', key: 'button'}),
            sameHome: route('/', '', [], {kind: 'overview', key: null}),
            example: route(`/examples/${data.demoId}`, ''),
            legacy: route('/components', `#${data.demoId}`),
            hashOnly: route('/components/button', '#api', [{prop_id: 'location.hash'}]),
            invalid: route('/components/does-not-exist', ''),
            search: chrome.searchResults('button', 'en-us', data.searchItems, 'button',
                data.index, data.labels, data.chrome),
            searchEmpty: chrome.searchResults('', 'zh-cn', data.searchItems, 'button',
                data.index, data.labels, data.chrome),
            searchMissing: chrome.searchResults('this-will-not-match', 'en-us', data.searchItems, 'button',
                data.index, data.labels, data.chrome),
            breadcrumb: chrome.syncBreadcrumb({kind: 'component', key: data.nestedPage},
                'en-us', data.index, data.labels, []),
            appearance: chrome.updateAppearanceChrome(
                {locale: 'en-us', direction: 'rtl', theme: 'dark', compact: true, happy: true},
                'en-us', data.menu, data.chrome, data.icon),
            themeBadges: chrome.updateThemeBadges({theme: 'dark', compact: true, happy: true}),
            searchLink: chrome.openSearchResult(1, 'button', data.index),
        };
        process.stdout.write(JSON.stringify(result));
    """
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603 - executes only this repository's test script
        [node, "-e", script],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    actual = json.loads(result.stdout)

    assert actual["home"] == [{"kind": "overview", "key": None, "initial_path": "/"}, {"noUpdate": True}]
    assert actual["component"] == [{"kind": "component", "key": "button"}, {"noUpdate": True}]
    assert actual["sameComponent"] == [{"noUpdate": True}, {"noUpdate": True}]
    assert actual["sameHome"] == [{"noUpdate": True}, {"noUpdate": True}]
    assert actual["example"] == [{"kind": "example", "key": demo_id}, {"noUpdate": True}]
    assert actual["legacy"] == [
        {"kind": "component", "key": demo_page},
        app.get_relative_path(f"/components/{demo_page}"),
    ]
    assert actual["hashOnly"] == [{"noUpdate": True}, {"noUpdate": True}]
    assert actual["invalid"] == [{"kind": "not-found", "key": None, "pathname": "/components/does-not-exist"}, {"noUpdate": True}]
    assert actual["search"][0] == serialized_tree(search_items(app, "en-us", "button"))
    assert actual["searchEmpty"][0] == serialized_tree(search_items(app, "zh-cn"))
    assert actual["searchEmpty"][3] is True
    assert actual["searchMissing"][0] == [{"key": "__empty", "label": text("search_empty", "en-us"), "disabled": True}]
    assert actual["breadcrumb"] == [serialized_tree(breadcrumb(app, nested_page.key, "en-us")), "en-us"]
    assert actual["appearance"][:2] == [text("direction_rtl_tooltip", "en-us")] * 2
    assert actual["appearance"][2] == serialized_tree(direction_switch_icon("rtl"))
    assert actual["appearance"][3] == serialized_tree(theme_menu("en-us"))
    assert actual["themeBadges"] == [{"display": "none"}, {"display": "none"}, {}, {}, {}]
    assert actual["searchLink"] == [app.get_relative_path("/components/button"), ""]
    assert resolve_route(f"/examples/{demo_id}", None)[0] == actual["example"][0]


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_virtual_table_rows_are_generated_without_shipping_ten_thousand_rows():
    source = bundled_clientside_script("table-virtual.js")
    script = """
        global.window = {dash_clientside: {}};
        eval(process.argv[1]);
        const update = window.dash_clientside.docs.updateVirtualTableData;
        const zh = update(4, false, {locale: 'zh-cn'});
        const en = update(4, false, {locale: 'en-us'});
        const empty = update(10000, true, {locale: 'zh-cn'});
        const large = update(10000, false, {locale: 'zh-cn'});
        process.stdout.write(JSON.stringify({zh, en, empty,
            large: {length: large[0].length, first: large[0][0], last: large[0][9999], disabled: large[1]}}));
    """
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603 - executes only this repository's test script
        [node, "-e", script, source],
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    actual = json.loads(result.stdout)
    assert actual["zh"] == [virtual_rows(4), True]
    assert actual["en"] == [localize_component(virtual_rows(4), "en-us"), True]
    assert actual["empty"] == [[], True]
    assert actual["large"] == {
        "length": 10000,
        "first": virtual_rows(1)[0],
        "last": virtual_rows(10000)[-1],
        "disabled": False,
    }
    assert len(render_document_json("table", "zh-cn", "/")) < 500_000


@pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is required for clientside callback tests")
def test_virtual_listy_items_are_generated_on_mount():
    source = bundled_clientside_script("listy-virtual.js")
    script = """
        global.window = {dash_clientside: {no_update: {noUpdate: true}}};
        eval(process.argv[1]);
        const items = window.dash_clientside.docs.populateVirtualListy('listy-virtual-demo');
        process.stdout.write(JSON.stringify({length: items.length, first: items[0], last: items.at(-1),
            missing: window.dash_clientside.docs.populateVirtualListy(null)}));
    """
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603 - executes only this repository's test script
        [node, "-e", script, source],
        text=True,
        capture_output=True,
        check=True,
        timeout=15,
    )
    assert json.loads(result.stdout) == {
        "length": 10000,
        "first": virtual_items(1)[0],
        "last": virtual_items(10000)[-1],
        "missing": {"noUpdate": True},
    }
    assert len(render_document_json("listy", "zh-cn", "/")) < 100_000
