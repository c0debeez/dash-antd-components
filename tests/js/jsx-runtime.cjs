const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const ts = require('typescript');
const React = require('react');
const {renderToStaticMarkup} = require('react-dom/server');

const runtime = {exports: {}};
const compiled = ts.transpileModule(fs.readFileSync('src/utils/jsxRuntime.ts', 'utf8'), {
    compilerOptions: {module: ts.ModuleKind.CommonJS, esModuleInterop: true},
}).outputText;
new Function('module', 'exports', 'require', compiled)(runtime, runtime.exports, require);
const {jsx, jsxs, jsxDEV, Fragment} = runtime.exports;

test('the Dash runtime handles static JSX without flattening dynamic arrays or losing null', () => {
    const calls = [];
    const host = (type, props, key) => {
        calls.push(type);
        return React.createElement(type, {...props, key});
    };
    const adapter = {};
    new Function('exports', 'require', 'window', compiled)(adapter, require, {
        ReactJSXRuntime: {jsx: host, jsxs: host},
    });
    const children = ['only child'];
    assert.equal(adapter.jsx('div', {children}).props.children, children);
    assert.equal(adapter.jsx('div', {children: null}).props.children, null);
    assert.equal(adapter.jsx('span', {children: 'title'}, 'a').key, 'a');
    adapter.jsxs('article', {children: ['title', 'body']});
    assert.deepEqual(calls, ['span', 'article']);
});

test('JSX creates elements and refs using the host React without mutating props', () => {
    const Component = React.forwardRef(() => null);
    const ref = React.createRef();
    const props = Object.freeze({ref, children: ['First', 'Second'], key: 'old'});
    const result = jsx(Component, props, 'new');
    const expected = React.createElement(Component, {...props, key: 'new'});
    assert.equal(result.$$typeof, expected.$$typeof);
    assert.equal(result.props.ref, ref);
    assert.equal(result.key, 'new');
    assert.deepEqual(result.props, expected.props);
    assert.equal(props.key, 'old');
    assert.equal(Fragment, React.Fragment);
    assert.equal(jsx('div', null).type, 'div');
});

test('static JSX siblings do not require keys, including development JSX', () => {
    for (const create of [jsxs, (type, props, key) => jsxDEV(type, props, key, true)]) {
        const errors = [];
        const original = console.error;
        console.error = (...args) => errors.push(args);
        try {
            const children = [jsx('span', {children: 'First'}), jsx('span', {children: 'Second'})];
            const props = Object.freeze({children: Object.freeze(children), title: 'Static'});
            const result = create('section', props, 'section');
            assert.equal(result.key, 'section');
            assert.equal(result.props.title, 'Static');
            assert.equal(renderToStaticMarkup(result), '<section title="Static"><span>First</span><span>Second</span></section>');
            assert.deepEqual(errors, []);
            assert.equal(props.children, children);
        } finally {
            console.error = original;
        }
    }
});

test('nested dynamic lists are not flattened and still report missing keys', () => {
    for (const [index, create] of [jsx, jsxs, (type, props) => jsxDEV(type, props, undefined, false)].entries()) {
        const errors = [];
        const original = console.error;
        console.error = (...args) => errors.push(args);
        try {
            const list = [jsx('span', {children: 'First'}), jsx('span', {children: 'Second'})];
            const Parent = ({children}) => React.createElement(`dynamic-list-${index}`, null, children);
            Parent.displayName = `DynamicList${index}`;
            const result = create(Parent, {children: create === jsxs ? ['Prefix', list] : list});
            if (create === jsxs) assert.equal(result.props.children[1], list);
            else assert.equal(result.props.children, list);
            renderToStaticMarkup(result);
            assert.ok(errors.some(args => String(args[0]).includes('unique "key"')), JSON.stringify({index, errors}));
        } finally {
            console.error = original;
        }
    }
});

test('both JSX runtime imports resolve to the host adapter in production and development', () => {
    const config = require('../../webpack.config.js');
    const webpack = require('webpack');
    for (const environment of [{}, {development: true}]) {
        const result = config(environment);
        const compiler = webpack(result);
        const resolver = compiler.resolverFactory.get('normal', {useSyncFileSystemCalls: true});
        const adapter = path.resolve('src/utils/jsxRuntime.ts');
        for (const name of ['react/jsx-runtime', 'react/jsx-dev-runtime']) {
            assert.equal(resolver.resolveSync({}, process.cwd(), name), adapter);
        }
        assert.equal(result.externals.react.root, 'React');
    }
});
