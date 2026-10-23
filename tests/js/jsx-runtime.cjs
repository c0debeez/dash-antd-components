const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const ts = require('typescript');
const React = require('react');

const runtime = {exports: {}};
const compiled = ts.transpileModule(fs.readFileSync('src/utils/jsxRuntime.ts', 'utf8'), {
    compilerOptions: {module: ts.ModuleKind.CommonJS, esModuleInterop: true},
}).outputText;
new Function('module', 'exports', 'require', compiled)(runtime, runtime.exports, require);
const {jsx, jsxs, jsxDEV, Fragment} = runtime.exports;

test('JSX creates elements and refs using the host React without mutating props', () => {
    const Component = React.forwardRef(() => null);
    const ref = React.createRef();
    const props = Object.freeze({ref, children: ['First', 'Second'], key: 'old'});
    const result = jsx(Component, props, 'new');
    const expected = React.createElement(Component, {...props, key: 'new'});
    assert.equal(result.$$typeof, expected.$$typeof);
    assert.equal(result.ref, ref);
    assert.equal(result.key, 'new');
    assert.deepEqual(result.props, expected.props);
    assert.equal(props.key, 'old');
    assert.equal(jsxs, jsx);
    assert.equal(jsxDEV, jsx);
    assert.equal(Fragment, React.Fragment);
    assert.equal(jsx('div', null).type, 'div');
});

test('both JSX runtime imports resolve to the host adapter in production and development', () => {
    const config = require('../../webpack.config.js');
    for (const environment of [{}, {development: true}]) {
        const result = config(environment);
        const adapter = path.resolve('src/utils/jsxRuntime.ts');
        assert.equal(result.resolve.alias['react/jsx-runtime$'], adapter);
        assert.equal(result.resolve.alias['react/jsx-dev-runtime$'], adapter);
        assert.equal(result.externals.react.root, 'React');
    }
});
