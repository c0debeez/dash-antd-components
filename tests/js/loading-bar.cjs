const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const ts = require('typescript');

const compiled = ts.transpileModule(fs.readFileSync('src/utils/dash3.ts', 'utf8'), {
    compilerOptions: {module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020},
}).outputText;
const api = {};
const state = {};
const context = {componentPath: ['props', 'children', 1], useSelector: select => select(state)};
const window = {dash_component_api: {useDashContext: () => context}};
vm.runInNewContext(compiled, {exports: api, require, window});

for (const index of [1, 10, 11]) {
    for (const suffix of [[], ['props', 'children', 0]]) {
        const path = JSON.stringify(['props', 'children', index, ...suffix]);
        state.loading = {[path]: [{}]};
        assert.equal(api.getLoadingStateTree(), index === 1);
    }
}
context.componentPath = [];
assert.equal(api.getLoadingStateTree(), true);
state.loading = {'[]': []};
assert.equal(api.getLoadingStateTree(), false);
