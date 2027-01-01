const assert = require("node:assert/strict");
const fs = require("node:fs");
const ts = require("typescript");
const { test } = require("node:test");
const React = require("react");

const identity = (value) => value;
let group;
let id = 0;
const modules = {
    react: {
        ...React,
        useCallback: identity,
        useMemo: (fn) => fn(),
        useRef: (current) => ({ current }),
        useEffect: () => {},
        useLayoutEffect: (fn) => fn(),
        useId: () => String(++id),
        useContext: () => group,
    },
    "utils/antd": {
        cleanAntdProps: (props) => ({ ...props }),
        resolveAntdProps: (props) => ({ ...props }),
        normalizeItemSlots: identity,
        normalizeRenderProp: identity,
        renderDashSlot: identity,
        renderDashSlotAtPath: identity,
    },
    "utils/dash3": { getContextPath: () => [], getLoadingState: () => false },
    "antd/es/image": Object.assign(() => null, { PreviewGroup: () => null }),
    "@ant-design/icons": {},
    "./AsyncBoundary": {},
    "./TableOverflowText": {},
    "./tableColumnOptions": {},
};

function load(file) {
    const source = fs.readFileSync("src/components/fragments/" + file, "utf8");
    const { outputText } = ts.transpileModule(source, {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            target: ts.ScriptTarget.ES2020,
            jsx: ts.JsxEmit.React,
            esModuleInterop: true,
        },
    });
    const exports = {};
    new Function("exports", "require", outputText)(exports, (name) => {
        if (name in modules) return modules[name];
        assert.match(name, /^antd\/es\//);
        return () => null;
    });
    return exports;
}

modules["utils/funcs"] = load("../../utils/funcs.ts");
modules["./tableCellRenderers"] = load("tableCellRenderers.tsx");

test("Table actions require a stable row key", () => {
    const Table = load("Table.tsx").default;
    const table = Table({
        rowKey: "id",
        columns: [{ renderType: "actions", actions: [{ key: "edit", label: "Edit" }] }],
        setProps: () => assert.fail("Missing key must not emit an action"),
    });
    const [button] = table.props.columns[0].render(undefined, {}, 0);
    assert.equal(button.props.disabled, true);
    button.props.onClick({ stopPropagation() {} });
});

test("Table edits only the nested target and preserves siblings", () => {
    const Table = load("Table.tsx").default;
    for (const field of ["children", "nodes"]) {
        const child = { id: 2, name: "before" };
        const dataSource = [{ id: 1, [field]: [child] }, { id: 3 }];
        let result;
        const table = Table({
            dataSource,
            rowKey: "id",
            expandable: field === "nodes" ? { childrenColumnName: field } : undefined,
            columns: [{ dataIndex: "name", editable: true }],
            setProps: (props) => (result = props.dataSource),
        });
        const input = table.props.columns[0].render("before", { ...child }, 0);
        input.props.onChange({ target: { value: "after" } });
        assert.equal(result[0][field][0].name, "after");
        assert.equal(child.name, "before");
        assert.equal(result[1], dataSource[1]);
    }
});

test("Tour distinguishes cancellation from rc-tour's close then finish", async () => {
    const Tour = load("Tour.tsx").default;
    const events = [];
    const tour = Tour({ n_close: 2, n_finish: 5, setProps: (event) => events.push(event) });
    tour.props.onClose();
    tour.props.onFinish();
    await Promise.resolve();
    assert.deepEqual(events, [{ open: false, n_finish: 6 }]);
    tour.props.onClose();
    await Promise.resolve();
    assert.deepEqual(events[1], { open: false, n_close: 3 });
});

test("ImagePreviewGroup reopens at the activated thumbnail, ignoring stale open info", () => {
    modules["./imagePreviewContext"] = load("imagePreviewContext.ts");
    const Group = load("ImagePreviewGroup.tsx").default;
    const Image = load("Image.tsx").default;
    const events = [];
    const gallery = Group({ current: 1, setProps: (event) => events.push(event) });
    group = gallery.props.children.props.value;
    const preview = gallery.props.preview;
    Image({ src: "hidden", preview: false });
    Image({ src: "a" });
    Image({ src: "b" });
    const third = Image({ src: "c" });
    preview.onChange(1);
    preview.onOpenChange(false);
    third.props.onClickCapture();
    preview.onOpenChange(true, { current: 1 });
    assert.deepEqual(events, [{ current: 1 }, { open: false }, { open: true, current: 2 }]);

    const explicit = Group({ items: ["a", { src: "b" }, "c"], setProps: (event) => events.push(event) });
    group = explicit.props.children.props.value;
    for (const [props, current] of [
        [{ src: "c" }, 2],
        [{ src: "a", preview: true }, 0],
        [{ src: "thumb", preview: { src: "b" } }, 1],
    ]) {
        Image(props).props.onKeyDownCapture({ key: "Enter" });
        explicit.props.preview.onOpenChange(true);
        assert.deepEqual(events.at(-1), { open: true, current });
    }
});
