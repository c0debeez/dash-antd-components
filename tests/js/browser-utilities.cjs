const assert = require('node:assert/strict');
const fs = require('node:fs');
const test = require('node:test');
const vm = require('node:vm');
const ts = require('typescript');

function load(path, globals) {
    const exports = {};
    const code = ts.transpileModule(fs.readFileSync(path, 'utf8'), {
        compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020},
    }).outputText;
    vm.runInNewContext(code, {exports, ...globals}, {filename: path});
    return exports;
}

function keyboard(platform = 'Linux x86_64') {
    const listeners = new Map();
    const cleanups = [];
    const document = {
        addEventListener: (type, listener) => {
            assert.equal(listeners.has(type), false, 'one browser listener per trigger');
            listeners.set(type, listener);
        },
        removeEventListener: (type, listener) => {
            assert.equal(listeners.get(type), listener);
            listeners.delete(type);
        },
    };
    class Element {
        constructor(isInput = false) {
            this.isInput = isInput;
        }
        matches() {
            return this.isInput;
        }
    }
    const react = {
        useEffect: effect => {
            const cleanup = effect();
            if (cleanup) cleanups.push(cleanup);
        },
        useRef: current => ({current}),
    };
    const api = load('src/utils/shortcut.ts', {
        document,
        Element,
        HTMLElement: Element,
        navigator: {platform},
        require: () => react,
    });
    const fire = (options = {}, path = []) => {
        const event = {
            type: 'keydown',
            key: 'k',
            ctrlKey: false,
            metaKey: false,
            altKey: false,
            shiftKey: false,
            defaultPrevented: false,
            composedPath: () => path,
            preventDefault() { this.defaultPrevented = true; },
            stopPropagation() { this.propagationStopped = true; },
            ...options,
        };
        listeners.get(event.type)?.(event);
        return event;
    };
    return {...api, Element, cleanups, fire, listeners};
}

test('mod follows the platform and rejects extra modifiers', () => {
    for (const [platform, mod, label] of [
        ['MacIntel', 'metaKey', '\u2318 K'],
        ['Win32', 'ctrlKey', 'Ctrl K'],
    ]) {
        const keys = keyboard(platform);
        const activated = [];
        keys.useShortcut({keys: ['mod+k', 'SHIFT + Esc'], preventDefault: true}, key => activated.push(key));
        assert.equal(keys.formatShortcut('mod+k'), label);
        assert.equal(keys.fire({[mod]: true, shiftKey: true}).defaultPrevented, false);
        assert.equal(keys.fire({[mod]: true}).defaultPrevented, true);
        keys.fire({key: 'Escape', shiftKey: true});
        assert.deepEqual(activated, ['mod+k', 'shift+escape']);
        assert.equal(keys.formatShortcut('k+ctrl'), '');
        keys.cleanups.pop()();
        assert.equal(keys.listeners.size, 0);
    }
});

test('cmd and ctrl stay distinct on Mac and Windows, including aliases', () => {
    for (const platform of ['MacIntel', 'Win32']) {
        const keys = keyboard(platform);
        const matches = [];
        keys.useShortcut({keys: ['cmd+k', 'Control+K']}, key => matches.push(key));
        keys.fire({metaKey: true});
        keys.fire({ctrlKey: true});
        keys.fire({ctrlKey: true, metaKey: true});
        assert.deepEqual(matches, ['meta+k', 'ctrl+k']);
        assert.equal(keys.formatShortcut('command+k'), keys.formatShortcut('cmd+k'));
        assert.equal(keys.formatShortcut('mod+enter'), platform === 'MacIntel' ? '\u2318 Enter' : 'Ctrl Enter');
        keys.cleanups.pop()();
    }
});

test('closest eligible local shortcut wins; typing and IME are protected', () => {
    const keys = keyboard();
    const root = new keys.Element();
    const inner = new keys.Element();
    const input = new keys.Element(true);
    const activated = [];
    keys.useShortcut({keys: 'mod+k'}, () => activated.push('global'));
    keys.useShortcut({keys: 'mod+k', scopeRef: {current: root}}, () => activated.push('outer'));
    keys.useShortcut(
        {keys: 'mod+k', scopeRef: {current: inner}, allowInInput: true, repeat: true, stopPropagation: true},
        () => activated.push('inner')
    );
    const path = [input, inner, root];
    keys.fire({ctrlKey: true, isComposing: true}, path);
    keys.fire({ctrlKey: true, keyCode: 229}, path);
    keys.fire({ctrlKey: true, defaultPrevented: true}, path);
    keys.fire({ctrlKey: true}, [input, root]);
    keys.fire({ctrlKey: true, repeat: true});
    assert.equal(keys.fire({ctrlKey: true, repeat: true}, path).propagationStopped, true);
    keys.fire({ctrlKey: true}, [root]);
    keys.fire({ctrlKey: true});
    assert.deepEqual(activated, ['inner', 'outer', 'global']);
    keys.cleanups.reverse().forEach(cleanup => cleanup());
    assert.equal(keys.listeners.size, 0);
});

test('shortcut listeners can target keyup independently of keydown', () => {
    const keys = keyboard();
    let count = 0;
    keys.useShortcut({keys: 'k', trigger: 'keyup'}, () => count++);
    keys.fire();
    keys.fire({type: 'keyup'});
    assert.equal(count, 1);
    keys.cleanups.pop()();
});

test('media query shares one browser subscriber and removes the last listener', () => {
    let requests = 0;
    const changes = new Set();
    const media = {
        matches: false,
        addEventListener: (type, callback) => {
            assert.equal(type, 'change');
            changes.add(callback);
        },
        removeEventListener: (_type, callback) => changes.delete(callback),
    };
    const {subscribeMediaQuery} = load('src/utils/mediaQuery.ts', {
        window: {matchMedia: () => { requests++; return media; }},
    });
    const seen = [];
    const first = subscribeMediaQuery('(prefers-color-scheme: dark)', () => seen.push('first'));
    const second = subscribeMediaQuery('(prefers-color-scheme: dark)', () => seen.push('second'));
    assert.equal(requests, 1);
    assert.equal(changes.size, 1);
    assert.equal(second.media, first.media);
    changes.forEach(change => change());
    first.unsubscribe();
    changes.forEach(change => change());
    second.unsubscribe();
    assert.deepEqual(seen, ['first', 'second', 'second']);
    assert.equal(changes.size, 0);

    const third = subscribeMediaQuery('(prefers-color-scheme: dark)', () => {});
    second.unsubscribe();
    assert.equal(changes.size, 1);
    third.unsubscribe();
    assert.equal(changes.size, 0);
    assert.equal(requests, 2);
});
