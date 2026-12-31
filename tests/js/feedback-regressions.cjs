const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const ts = require("typescript");

const host = {};
const document = {
    body: {},
    querySelector(selector) {
        if (selector === "[") throw new SyntaxError();
        return selector === "#host" ? host : null;
    },
};
const registry = {
    container: (trigger) => trigger.parentElement,
    ceil: Math.ceil,
    round: Math.round,
    label: (value, success) => value + "/" + success,
};

function load(path, imports = {}) {
    const code = ts.transpileModule(fs.readFileSync(path, "utf8"), {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            target: ts.ScriptTarget.ES2020,
            jsx: ts.JsxEmit.React,
            esModuleInterop: true,
        },
    }).outputText;
    const exports = {};
    vm.compileFunction(code, ["exports", "require", "document", "window"])(exports, (id) => imports[id], document, {
        dashAntdFunctions: registry,
    });
    return exports;
}

const { resolveProp } = load("src/utils/funcs.ts");
const imports = {
    react: React,
    "utils/antd": {
        resolveAntdProps: (props) => resolveProp(props, { props }),
        renderDashSlot: (value) => value,
        renderRefableChild: (value) => value,
    },
    "utils/dash3": { getLoadingState: () => false },
};

function popconfirm() {
    const updates = [];
    const ref = { current: false };
    let localOpen;
    const { default: Popconfirm } = load("src/components/fragments/Popconfirm.tsx", {
        ...imports,
        "antd/es/popconfirm": "Popconfirm",
        react: {
            ...React,
            useRef: () => ref,
            useState(initial) {
                localOpen ??= initial;
                return [
                    localOpen,
                    (next) => {
                        localOpen = next;
                    },
                ];
            },
        },
    });
    return {
        updates,
        render: (props) => Popconfirm({ ...props, setProps: (patch) => updates.push(patch) }).props,
    };
}

test("Popconfirm resolves selectors lazily and preserves named container callbacks", () => {
    const { render } = popconfirm();
    const container = (value) => render({ getPopupContainer: value }).getPopupContainer;
    assert.equal(container("#host")(), host);
    assert.equal(container("#missing")(), document.body);
    assert.equal(container("[")(), document.body);
    assert.equal(container({ function: "container" })({ parentElement: host }), host);
    assert.equal(container(undefined), undefined);
});

test("Popconfirm keeps the first default-open confirmation visible until Dash closes it", () => {
    const { render, updates } = popconfirm();
    const props = { defaultOpen: true, closeOnConfirm: false };
    const popup = render(props);
    assert.equal(popup.open, true);
    popup.onConfirm();
    popup.onOpenChange(false);
    assert.deepEqual(updates, [{ n_confirm: 1 }]);
    assert.equal(render(props).open, true);
    assert.equal(render({ ...props, open: false }).open, false);
    render(props).onOpenChange(false);
    assert.equal(render(props).open, false);
    assert.deepEqual(updates.at(-1), { open: false });
});

test("Popconfirm still closes on confirmation by default", () => {
    const { render, updates } = popconfirm();
    const popup = render({ defaultOpen: true });
    popup.onConfirm();
    popup.onOpenChange(false);
    assert.deepEqual(updates[0], { n_confirm: 1, open: false });
    assert.equal(render({ defaultOpen: true }).open, false);
});

const { default: Progress } = load("src/components/fragments/Progress.tsx", {
    ...imports,
    "antd/es/progress": require("antd/lib/progress"),
});
const progress = (props) => renderToStaticMarkup(React.createElement(Progress, props));

test("rounded steps do not mark incomplete Progress as successful", () => {
    const html = progress({ steps: 5, percent: 91, rounding: { function: "ceil" } });
    assert.equal(html.match(/ant-progress-steps-item-active/g).length, 5);
    assert.match(html, /ant-progress-status-normal/);
    assert.match(html, /aria-valuenow="91"/);
    assert.match(html, />91%<\/span>/);
});

test("Progress rounds integer percentage ties without losing precision", () => {
    const html = progress({
        steps: { count: 50, gap: 2 },
        percent: 29,
        rounding: { function: "round" },
        format: { function: "label" },
        success: { percent: 10 },
        status: "active",
    });
    assert.equal(html.match(/ant-progress-steps-item-active/g).length, 15);
    assert.match(html, /ant-progress-status-active/);
    assert.match(html, />29\/10<\/span>/);
    assert.match(html, /aria-valuenow="29"/);
});
