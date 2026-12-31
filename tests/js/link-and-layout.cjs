const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const React = require("react");
const { renderToStaticMarkup } = require("react-dom/server");
const ts = require("typescript");

function load(path, overrides = {}) {
    const source = ts.transpileModule(fs.readFileSync("src/" + path, "utf8"), {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            target: ts.ScriptTarget.ES2020,
            jsx: ts.JsxEmit.React,
            esModuleInterop: true,
        },
    }).outputText;
    const imports = {
        "utils/antd": { stripDashMetaProps: (props) => props },
        "utils/dash3": {
            getChildProps: (child) => child.props,
            getContextPath: () => [],
            getLoadingState: () => false,
            renderDashComponents: (props) => props,
        },
        "utils/funcs": { resolveProp: (value) => value },
        ...overrides,
    };
    const exports = {};
    vm.compileFunction(source, ["require", "exports"])(
        (name) => imports[name] ?? require(name.replace("antd/es/", "antd/lib/")),
        exports
    );
    return exports;
}

test("Link ignores copy and cancelled clicks, but counts and routes a normal click", () => {
    const updates = [];
    const routes = [];
    let props;
    const Link = load("components/fragments/Link.tsx", {
        "antd/es/typography": {
            Link(value) {
                props = value;
                return null;
            },
        },
        "hooks/useTypographyEvents": load("hooks/useTypographyEvents.ts"),
        "utils/links": {
            useLinks:
                ({ href }) =>
                () =>
                    routes.push(href),
        },
        "utils/antd": {
            normalizeTypographyCopyable: (_, context, events) => events,
            normalizeTypographyEditable: () => false,
            resolveAntdProps: (value) => value,
        },
    }).default;
    renderToStaticMarkup(
        React.createElement(Link, { href: "/next", copyable: true, setProps: (v) => updates.push(v) })
    );
    // The Ant Design copy button stops propagation before the link's bubble handler.
    props.onClickCapture?.({ defaultPrevented: false });
    props.copyable.onCopy();
    props.onClick?.({ defaultPrevented: true });
    assert.deepEqual(updates, [{ n_copy: 1 }]);
    assert.deepEqual(routes, []);
    props.onClick({ defaultPrevented: false });
    assert.deepEqual(updates, [{ n_copy: 1 }, { n_clicks: 1 }]);
    assert.deepEqual(routes, ["/next"]);
});

const Splitter = load("components/fragments/Splitter.tsx", {
    "hooks/useDashDraft": load("hooks/useDashDraft.ts"),
    "utils/object": load("utils/object.ts"),
}).default;
const CompactSpace = load("components/fragments/CompactSpace.tsx").default;

function render(Component, props) {
    return renderToStaticMarkup(
        React.createElement(Component, props, React.createElement("div"), React.createElement("div", { size: 240 }))
    );
}

test("Splitter keeps the first panel flexible when only the second has a size", () => {
    const html = render(Splitter, {});
    assert.equal(html.match(/flex-basis:240px/g)?.length, 1);
    assert.match(html, /<div><\/div>.*flex-basis:240px/);
    assert.match(render(Splitter, { sizes: [100, 200] }), /flex-basis:100px.*flex-basis:200px/);
});

for (const [Component, verticalClass] of [
    [Splitter, /ant-splitter-vertical/],
    [CompactSpace, /ant-space-compact-vertical/],
]) {
    test(Component.name + " honors vertical unless orientation is explicit", () => {
        assert.match(render(Component, { vertical: true }), verticalClass);
        assert.doesNotMatch(render(Component, { vertical: true, orientation: "horizontal" }), verticalClass);
        assert.doesNotMatch(render(Component, {}), verticalClass);
    });
}
