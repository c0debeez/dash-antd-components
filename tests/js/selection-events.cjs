const assert = require("node:assert/strict");
const fs = require("node:fs");
const { test } = require("node:test");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const ts = require("typescript");

// Capture the Ant Design boundary while running the actual Dash event adapters.
let control;
function capture(props) {
    control = props;
    return null;
}
const modules = {
    react: React,
    "antd/es/radio": capture,
    "antd/es/select": capture,
    "antd/es/auto-complete": capture,
    "antd/es/config-provider": {},
    "utils/dash3": { getContextPath: () => [], getLoadingState: () => false },
    "utils/links": {},
    "utils/locales": {},
    "hooks/useTagRenderer": { useTagRenderer: () => undefined },
};
function load(file) {
    const { outputText } = ts.transpileModule(fs.readFileSync(`src/${file}`, "utf8"), {
        fileName: file,
        compilerOptions: { module: ts.ModuleKind.CommonJS, jsx: ts.JsxEmit.React, esModuleInterop: true },
    });
    const exports = {};
    new Function("exports", "require", "window", outputText)(exports, (name) => modules[name], globalThis);
    return exports;
}
modules["utils/object"] = load("utils/object.ts");
modules["utils/funcs"] = load("utils/funcs.ts");
modules["hooks/useDashDraft"] = load("hooks/useDashDraft.ts");
modules["../hooks/useDashInputEvents"] = modules["../../hooks/useDashInputEvents"] =
    load("hooks/useDashInputEvents.ts");
modules["utils/antd"] = { ...load("utils/antd.tsx"), withDefaultConfigProvider: (child) => child };

function render(name, props, updates = []) {
    const Component = load(`components/fragments/${name}.tsx`).default;
    control = undefined;
    renderToStaticMarkup(React.createElement(Component, { ...props, setProps: (patch) => updates.push(patch) }));
    return control;
}

test("Radio keeps the form event and reports checked independently of value", () => {
    const updates = [];
    const events = [];
    const radio = render("Radio", { value: "A", onChange: (event) => events.push(event) }, updates);
    assert.equal(radio.value, "A");
    for (const checked of [true, false]) {
        const event = { target: { type: "radio", value: "A", checked } };
        radio.onChange(event);
        assert.equal(events.pop(), event);
        assert.deepEqual(updates.pop(), { checked });
    }
});

test("Select search output never controls or enables search on Dash feedback", () => {
    const updates = [];
    const search = render("Select", { showSearch: true }, updates).showSearch;
    search.onSearch("typed");
    assert.deepEqual(updates, [{ searchValue: "typed" }]);
    const echo = updates[0];
    const showSearch = Object.freeze({ searchValue: "controlled" });
    const select = render("Select", { ...echo, showSearch });
    assert.equal(select.searchValue, undefined);
    assert.equal(select.showSearch.searchValue, "controlled");
    assert.equal(render("Select", { ...echo, showSearch: true }).showSearch.searchValue, undefined);
    assert.equal(render("Select", echo).showSearch, undefined);
    assert.equal(render("Select", { ...echo, showSearch: false }).showSearch, false);
});

test("AutoComplete selection reports selectedValue immediately but waits for blur or Enter to commit value", () => {
    const updates = [];
    const input = render("AutoComplete", { debounce: true }, updates);
    input.onChange("A");
    input.onChange("Alpha");
    input.onSelect("Alpha");
    assert.deepEqual(updates, [{ selectedValue: "Alpha" }]);
    input.onBlur();
    assert.deepEqual(updates.slice(1), [{ value: "Alpha", n_blur: 1 }]);
    input.onChange("Beta");
    input.onSelect("Beta");
    input.onKeyDown({ key: "Enter" });
    assert.deepEqual(updates.slice(2), [{ selectedValue: "Beta" }, { value: "Beta", n_submit: 1 }]);
});

test("AutoComplete commits the selected value only once with or without a delay", async () => {
    for (const debounce of [false, 10]) {
        const updates = [];
        const input = render("AutoComplete", { debounce }, updates);
        input.onChange("Alpha");
        input.onSelect("Alpha");
        if (debounce) {
            assert.deepEqual(updates, [{ selectedValue: "Alpha" }]);
            await new Promise((resolve) => setTimeout(resolve, 20));
        }
        assert.deepEqual(
            updates.filter((patch) => "value" in patch),
            [{ value: "Alpha" }]
        );
    }
});
