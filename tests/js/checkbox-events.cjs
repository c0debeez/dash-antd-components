const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");

const react = {
    createElement: (type, props, ...children) => ({ type, props, children }),
    useCallback: (callback) => callback,
};
const modules = {
    react,
    "antd/es/checkbox": () => null,
    "utils/antd": { resolveAntdProps: (props) => props },
    "utils/dash3": { getLoadingState: () => false },
};
const compiled = ts.transpileModule(fs.readFileSync("src/components/fragments/Checkbox.tsx", "utf8"), {
    compilerOptions: {
        module: ts.ModuleKind.CommonJS,
        jsx: ts.JsxEmit.React,
        esModuleInterop: true,
    },
}).outputText;
const context = {
    exports: {},
    require: (name) => {
        assert.ok(name in modules, `Unexpected dependency: ${name}`);
        return modules[name];
    },
};
vm.runInNewContext(compiled, context);
const Checkbox = context.exports.default;

const events = [];
let fieldChecked = true;
const control = Checkbox({
    checked: true,
    n_blur: 2,
    onChange: (event) => {
        fieldChecked = event.target.checked;
        events.push(["form-change", event]);
    },
    onBlur: (event) => events.push(["form-blur", event]),
    setProps: (props) => events.push(["dash", JSON.parse(JSON.stringify(props))]),
});
for (const checked of [false, true, false]) {
    const event = { target: { checked }, nativeEvent: {} };
    control.props.onChange(event);
    assert.equal(fieldChecked, checked);
    assert.deepEqual(events.splice(0), [
        ["form-change", event],
        ["dash", { checked }],
    ]);
}
const blurEvent = { target: {} };
control.props.onBlur(blurEvent);
assert.deepEqual(events.splice(0), [
    ["form-blur", blurEvent],
    ["dash", { n_blur: 3 }],
]);

const standaloneUpdates = [];
const standalone = Checkbox({
    defaultChecked: true,
    setProps: (props) => standaloneUpdates.push(JSON.parse(JSON.stringify(props))),
});
standalone.props.onChange({ target: { checked: false } });
assert.deepEqual(standaloneUpdates, [{ checked: false }]);
assert.equal(standalone.props.checked, undefined);
assert.equal(standalone.props.defaultChecked, true);

const formOnly = Checkbox({
    onChange: (event) => {
        fieldChecked = event.target.checked;
    },
});
formOnly.props.onChange({ target: { checked: true } });
assert.equal(fieldChecked, true);
