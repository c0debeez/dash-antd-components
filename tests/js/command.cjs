const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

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
    vm.compileFunction(code, ["exports", "require", "document", "HTMLElement", "clearTimeout"])(
        exports,
        (id) => imports[id],
        { activeElement: null },
        class {},
        clearTimeout
    );
    return exports;
}

const model = load("src/components/fragments/commandModel.ts");
const items = [
    {
        key: "general",
        label: "General",
        children: [
            { key: "new", label: "New project", keywords: ["create workspace"] },
            { key: "delete", label: "Delete project", disabled: true },
            { key: "save", label: "Save project" },
        ],
    },
    { key: "disabled", label: "Unavailable group", disabled: true, children: [{ key: "edit", label: "Edit project" }] },
];

test("filters label, keywords and multiple terms while retaining slot paths", () => {
    const tree = model.filterCommands(items, (item) => model.matchesCommand("PROJECT create", item));
    assert.equal(tree.length, 1);
    assert.equal(tree[0].children.length, 1);
    assert.equal(tree[0].children[0].item.key, "new");
    assert.deepEqual(tree[0].children[0].path, [0, "children", 0]);
});

test("skips disabled options and disabled groups while wrapping the cursor", () => {
    const commands = model.enabledCommands(model.filterCommands(items, () => true));
    assert.deepEqual(
        commands.map(({ item }) => item.key),
        ["new", "save"]
    );
    assert.equal(model.nextCommand(commands, "new", -1).item.key, "save");
    assert.equal(model.nextCommand(commands, "save", 1).item.key, "new");
    assert.equal(model.nextCommand(commands, null, -1).item.key, "save");
});

function render(props = {}, runEffects = false) {
    const updates = [];
    const react = {
        createElement(type, props, ...children) {
            return { type, props: props ?? {}, children };
        },
        isValidElement: (node) => !!node?.type,
        useCallback: (fn) => fn,
        useContext: () => ({ locale: { locale: "en-us" } }),
        useEffect: (effect) => runEffects && effect(),
        useLayoutEffect: () => undefined,
        useId: () => "test",
        useMemo: (fn) => fn(),
        useRef: (current) => ({ current }),
        useState: (value) => [value, () => undefined],
    };
    let shortcut;
    const { default: wrapper } = load("src/components/fragments/Command.tsx", {
        react,
        "antd/es/config-provider": { ConfigContext: {} },
        "antd/es/empty": "Empty",
        "antd/es/input": "Input",
        "antd/es/modal": "Modal",
        "antd/es/spin": "Spin",
        "antd/es/theme": { useToken: () => ({ token: require("antd").theme.getDesignToken() }) },
        "utils/fonts": load("src/utils/fonts.ts", { "antd/es/theme": require("antd").theme }),
        "utils/antd": { renderDashSlotAtPath: (node) => node, withDefaultConfigProvider: (node) => node },
        "utils/dash3": { getContextPath: () => [], getLoadingState: () => false, stringifyId: (id) => id },
        "utils/funcs": { resolveProp: () => (input) => react.createElement("BorderBeam", {}, input) },
        "utils/shortcut": {
            formatShortcut: () => "Ctrl K",
            useShortcut: (options, onPress) => {
                shortcut = { options, onPress };
            },
        },
        "./commandModel": model,
    });
    const component = wrapper({ items, setProps: (patch) => updates.push(patch), ...props });
    return { root: component.type(component.props), updates, shortcut };
}

function find(node, predicate) {
    if (Array.isArray(node)) return node.map((child) => find(child, predicate)).find(Boolean);
    if (!node?.props) return undefined;
    return predicate(node) ? node : find(node.children, predicate);
}

test("filtered results publish the visible cursor or null without echoing a matching key", () => {
    const filtered = (searchValue, activeKey) => render({ mode: "modal", open: true, searchValue, activeKey }, true);
    const { root, updates } = filtered("create", "save");
    assert.deepEqual(updates, [{ activeKey: "new" }]);
    const input = find(root, (node) => node.props.role === "combobox");
    input.props.onKeyDown({ key: "Enter", nativeEvent: {}, preventDefault() {} });
    assert.equal(updates[1].selectedKey, "new");
    assert.deepEqual(filtered("missing", "save").updates, [{ activeKey: null }]);
    assert.deepEqual(filtered("create", "new").updates, []);
    assert.deepEqual(filtered("missing", null).updates, []);
});

test("inline input can be wrapped without losing its combobox relationships", () => {
    const { root, shortcut } = render({ open: true, inputClassName: "search", inputRender: { function: "wrap" } });
    assert.equal(root.props["data-open"], true);
    assert.equal(shortcut.options.keys, undefined);
    const wrapper = find(root, (node) => node.type === "BorderBeam");
    const input = find(wrapper, (node) => node.props.role === "combobox");
    assert.equal(input.props.className, "search");
    assert.equal(input.props["aria-expanded"], true);
    const listbox = find(root, (node) => node.props.role === "listbox");
    const active = find(root, (node) => node.props.role === "option" && node.props["aria-selected"]);
    assert.equal(input.props["aria-controls"], listbox.props.id);
    assert.equal(input.props["aria-activedescendant"], active.props.id);
});

test("modal uses the shared shortcut, skips disabled commands, and selects atomically outside IME", () => {
    const { root, updates, shortcut } = render({ mode: "modal", open: true, n_selects: 4, shortcut: "mod+k" });
    assert.equal(shortcut.options.keys, "mod+k");
    assert.equal(shortcut.options.allowInInput, true);
    const modal = find(root, (node) => node.type === "Modal");
    assert.equal(modal.props.open, true);
    const input = find(modal, (node) => node.props.role === "combobox");
    const key = (key, isComposing = false) =>
        input.props.onKeyDown({ key, nativeEvent: { isComposing }, preventDefault() {} });
    key("Enter", true);
    assert.deepEqual(updates, []);
    key("ArrowDown");
    assert.equal(updates[0].activeKey, "save");
    key("Enter");
    assert.equal(updates[1].selectedKey, "new");
    assert.equal(updates[1].n_selects, 5);
    assert.equal(updates[1].open, false);
    assert.equal(updates[1].searchValue, "");
});
