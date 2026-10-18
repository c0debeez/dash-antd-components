const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");
const { execFileSync } = require("node:child_process");
const { performance } = require("node:perf_hooks");

const baselineArgument = process.argv.find(argument => argument === "--baseline" || argument.startsWith("--baseline="));
const baseline = Boolean(baselineArgument);
const baselineRef = baselineArgument?.split("=")[1] || "HEAD";
function load(file, modules = {}, globals = {}) {
    const source = baseline
        ? execFileSync("git", ["show", `${baselineRef}:${file}`], { encoding: "utf8" })
        : fs.readFileSync(file, "utf8");
    const compiled = ts.transpileModule(source, {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
    }).outputText;
    const context = {
        exports: {}, Object, Array, Date, Map, Set, WeakMap, WeakSet, console,
        require: name => modules[name],
        ...globals,
    };
    vm.compileFunction(compiled, Object.keys(context), { filename: file })(...Object.values(context));
    return context.exports;
}

const window = { dashAntdFunctions: { test: (value, options, context) => value + options.offset + context.value } };
const { resolveProp } = load("src/utils/funcs.ts", { "utils/object": {} }, { window });
const options = Array.from({ length: 10000 }, (_, value) => ({ value, label: `Option ${value}`, meta: { disabled: false } }));

if (process.argv.includes("--benchmark")) {
    for (let i = 0; i < 10; i++) resolveProp(options);
    const samples = [];
    for (let batch = 0; batch < 9; batch++) {
        const start = performance.now();
        for (let i = 0; i < 20; i++) resolveProp(options);
        samples.push((performance.now() - start) / 20);
    }
    samples.sort((a, b) => a - b);
    console.log(JSON.stringify({ baseline, rows: options.length, medianMs: samples[4], p95Ms: samples[8], sameReference: resolveProp(options) === options }));
    process.exit(0);
}

assert.equal(resolveProp(options), options);
const context = { value: 2 };
const source = Object.freeze({
    unchanged: options,
    nested: Object.freeze({ callback: { function: "test", options: { offset: 3 } } }),
});
const resolved = resolveProp(source, context);
assert.notEqual(resolved, source);
assert.equal(resolved.unchanged, options);
assert.notEqual(resolved.nested, source.nested);
assert.equal(resolved.nested.callback(4), 9);
context.value = 5;
assert.equal(resolved.nested.callback(4), 12);
window.dashAntdFunctions.test = () => "replacement";
assert.equal(resolved.nested.callback(), "replacement");
const descriptor = { namespace: "dash_html_components", type: "Div", props: { children: source } };
assert.equal(resolveProp(descriptor), descriptor);
const cyclic = [];
cyclic.push(cyclic);
assert.equal(resolveProp(cyclic), cyclic);
const shared = { render: { function: "test" } };
const aliases = resolveProp([shared, shared]);
assert.equal(aliases[0], aliases[1]);
assert.equal(typeof aliases[1].render, "function");
assert.throws(() => resolveProp({ function: "test", options: JSON.parse('{"__proto__": {}}') }), /unsafe/);
let getterCalled = false;
Object.defineProperty(window.dashAntdFunctions, "getter", { get() { getterCalled = true; } });
const originalError = console.error;
console.error = () => {};
let late;
try {
    assert.equal(resolveProp({ function: "getter" })(), undefined);
    late = resolveProp({ function: "late" });
    assert.equal(late(), undefined);
} finally {
    console.error = originalError;
}
assert.equal(getterCalled, false);
window.dashAntdFunctions.late = () => "registered";
assert.equal(late(), "registered");
console.log("Conversion reference and FunctionProps contracts passed");
