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

test('resize bursts schedule one frame with the latest entry and cancel on cleanup', () => {
    const frames = new Map();
    const received = [];
    let cleanup, notify, disconnected = false, scheduled = 0;
    const {useResizeObserver} = load('src/utils/useResizeObserver.ts', {
        require: () => ({
            useEffectEvent: callback => callback,
            useEffect: effect => { cleanup = effect(); },
        }),
        ResizeObserver: class {
            constructor(callback) { notify = callback; }
            observe() {}
            disconnect() { disconnected = true; }
        },
        requestAnimationFrame(callback) {
            frames.set(++scheduled, callback);
            return scheduled;
        },
        cancelAnimationFrame: id => frames.delete(id),
    });
    useResizeObserver(() => ({}), entry => received.push(entry.width), []);
    notify([{width: 100}]);
    notify([{width: 200}]);
    assert.equal(scheduled, 1);
    frames.get(1)();
    frames.delete(1);
    assert.deepEqual(received, [200]);
    notify([{width: 300}]);
    assert.equal(frames.size, 1);
    cleanup();
    assert.equal(disconnected, true);
    assert.equal(frames.size, 0);
});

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
        useEffectEvent: callback => callback,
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
