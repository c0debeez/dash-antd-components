import json
import shutil
import subprocess
from types import SimpleNamespace

from src.callbacks.app.preferences import register_callbacks


def test_docs_theme_transition_initialization_fallback_and_latest_preference():
    scripts = []
    register_callbacks(SimpleNamespace(clientside_callback=lambda script, *args, **kwargs: scripts.append(script)))
    node = shutil.which("node")
    assert node is not None
    result = subprocess.run(  # noqa: S603
        [
            node,
            "-e",
            r"""
const assert = require('node:assert/strict');
const project = eval(`(${JSON.parse(require('node:fs').readFileSync(0, 'utf8'))})`);
const classes = new Set();
const props = {};
const transitions = [];
global.document = {
    documentElement: {
        classList: {
            contains: name => classes.has(name),
            toggle: (name, enabled) => enabled ? classes.add(name) : classes.delete(name)
        }, style: {}
    },
    getElementById: () => ({getBoundingClientRect: () => ({left: 100, top: 10, width: 40, height: 40})})
};
global.window = {
    localStorage: {}, ReactDOM: {flushSync: update => update()},
    matchMedia: () => ({matches: false, addEventListener: () => {}}),
    dash_antd_components: {runTransition: async (id, update, options) => {
        transitions.push({id, options}); update();
    }}
};
global.dash_clientside = {no_update: null, set_props: (id, value) => {props[id] = value;}};
(async () => {
    await project({theme: 'dark'});
    assert.equal(transitions.length, 0, 'initial preference must not animate');
    await project({theme: 'light'});
    assert.deepEqual(transitions[0], {
        id: 'docs-theme-transition', options: {origin: {x: 120, y: 30}, reverse: false}
    });
    await project({theme: 'dark', compact: true});
    assert.equal(transitions[1].options.reverse, true);
    assert.deepEqual(props['config-provider'].theme.algorithm, ['dark', 'compact']);
    await project({theme: 'dark', locale: 'en-us', compact: false, happy: true});
    assert.equal(transitions.length, 2, 'non-color preferences must not animate');
    assert.equal(props['config-provider'].locale, 'en-us');
    assert.equal(props['happy-provider'].disabled, false);

    // Controller registration may lag the first user interaction.
    window.dash_antd_components.runTransition = async () => {throw Error('not mounted');};
    await project({theme: 'light'});
    assert.equal(classes.has('light'), true);
    assert.equal(props.sider.theme, 'light');

    const pending = [];
    window.dash_antd_components.runTransition = (id, update) => new Promise(resolve => {
        pending.push(() => {update(); resolve();});
    });
    const stale = project({theme: 'dark'});
    await project({theme: 'light', direction: 'rtl'});
    pending.shift()();
    await stale;
    assert.equal(classes.has('light'), true, 'queued stale update must not overwrite the latest selection');
    assert.equal(props['config-provider'].direction, 'rtl');

    window.__usagePreferences = {theme: 'system'};
    window.__usageThemeMediaListener({matches: true});
    assert.deepEqual(props.preferences.data, {theme: 'system', systemDark: true});
})().catch(error => { console.error(error); process.exitCode = 1; });
""",
        ],
        input=json.dumps(scripts[-1]),
        text=True,
        capture_output=True,
    )
    assert result.returncode == 0, result.stdout + result.stderr
