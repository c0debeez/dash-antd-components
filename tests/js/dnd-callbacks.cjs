const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const ts = require('typescript');

const react = {
    createElement: (type, props) => ({type, props}),
    useRef: value => ({current: value}),
    useMemo: factory => factory(),
    useCallback: callback => callback,
    useEffect: effect => effect(),
};
const runtime = {exports: {}};
const compiled = ts.transpileModule(fs.readFileSync('src/components/fragments/DndKit.tsx', 'utf8'), {
    compilerOptions: {module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.React, esModuleInterop: true},
}).outputText;
new Function('module', 'exports', 'require', compiled)(runtime, runtime.exports, id => id === 'react' ? react : {});
const provider = options => runtime.exports.DragDropProvider({children: null, ...options}).props;

test('local sorting binds only the drop callback, not empty React-render barriers', () => {
    const props = provider({publishState: false});
    for (const name of ['onBeforeDragStart', 'onDragStart', 'onDragOver', 'onDragMove', 'onCollision']) {
        assert.equal(props[name], undefined, name);
    }
    assert.equal(typeof props.onDragEnd, 'function');
    assert.equal(provider({publishState: false, eventTypes: []}).onDragEnd, undefined);
});

test('state publication and explicit event subscriptions retain their handlers', () => {
    const state = provider({eventTypes: []});
    for (const name of ['onBeforeDragStart', 'onDragStart', 'onDragOver', 'onDragEnd']) {
        assert.equal(typeof state[name], 'function', name);
    }
    const move = provider({publishState: false, eventTypes: ['dragMove']});
    assert.equal(typeof move.onDragMove, 'function');
    assert.equal(typeof move.onDragEnd, 'function');
    assert.equal(move.onDragOver, undefined);
    assert.equal(typeof provider({publishState: false, eventTypes: ['collision']}).onCollision, 'function');
});

test('drop-only publication preserves final indices without publishing visual state', () => {
    const updates = [];
    provider({publishState: false, setProps: value => updates.push(value)}).onDragEnd({
        operation: {source: {id: 'row-1', index: 2, initialIndex: 0}, target: {id: 'row-1'}},
    });
    assert.equal(updates.length, 1);
    assert.deepEqual(Object.keys(updates[0]), ['dragEvent']);
    assert.equal(updates[0].dragEvent.source.index, 2);
    assert.equal(updates[0].dragEvent.type, 'dragEnd');
});
