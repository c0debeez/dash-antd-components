const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

function mount(overrides = {}, direction = "ltr") {
    const state = [];
    const effects = [];
    const pending = [];
    const updates = [];
    let cursor = 0;
    let capture;
    let output;
    const root = {
        offsetWidth: 200,
        parentElement: { clientWidth: 420 },
    };
    const handle = {
        focus() {},
        setPointerCapture(id) {
            capture = id;
        },
        hasPointerCapture(id) {
            return capture === id;
        },
        releasePointerCapture() {
            capture = undefined;
        },
    };
    const react = {
        createElement: (type, props, ...children) => ({ type, props, children }),
        useRef: (value) => (state[cursor++] ??= { current: value }),
        useId: () => "generated-id",
        useCallback(callback) {
            return (state[cursor++] ??= callback);
        },
        useContext: () => ({ direction }),
        useState(value) {
            const index = cursor++;
            const slot = (state[index] ??= { value });
            return [
                slot.value,
                (next) => {
                    slot.value = typeof next === "function" ? next(slot.value) : next;
                },
            ];
        },
        useLayoutEffect(effect, dependencies) {
            const index = cursor++;
            const previous = effects[index];
            if (!previous || dependencies.some((value, i) => !Object.is(value, previous.dependencies[i]))) {
                pending.push(() => {
                    previous?.cleanup?.();
                    effects[index] = { dependencies, cleanup: effect() };
                });
            }
        },
    };
    const imports = {
        react,
        "antd/es/config-provider": {},
        "antd/es/layout": { Sider: "aside" },
        "antd/es/theme": { useToken: () => ({ token: { colorPrimary: "blue" } }) },
        "utils/antd": {
            stripDashMetaProps: (items) =>
                Object.fromEntries(
                    Object.entries(items).filter(
                        ([key]) =>
                            ![
                                "key",
                                "setProps",
                                "loading_state",
                                "componentPath",
                                "_dashprivate_layout",
                                "persistence",
                                "persisted_props",
                                "persistence_type",
                            ].includes(key)
                    )
                ),
        },
        "utils/dash3": { getLoadingState: () => false, stringifyId: String },
        "utils/funcs": { resolveProp: (value) => value },
        "utils/object": {
            omit: (keys, items) => Object.fromEntries(Object.entries(items).filter(([key]) => !keys.includes(key))),
        },
    };
    const source = ts.transpileModule(fs.readFileSync("src/components/fragments/Sider.tsx", "utf8"), {
        compilerOptions: {
            module: ts.ModuleKind.CommonJS,
            target: ts.ScriptTarget.ES2020,
            jsx: ts.JsxEmit.React,
            esModuleInterop: true,
        },
    }).outputText;
    const exports = {};
    vm.compileFunction(source, ["require", "exports"])((name) => imports[name], exports);
    const props = { resizable: true, setProps: (change) => updates.push(change), ...overrides };
    const render = (changes) => {
        Object.assign(props, changes);
        // Flush layout effects that measure geometry, as React does before painting.
        for (let i = 0; i < 2; i++) {
            cursor = 0;
            output = exports.default(props);
            output.props.ref.current = root;
            root.offsetWidth = Number(output.props.collapsed ? output.props.collapsedWidth : output.props.width);
            pending.splice(0).forEach((effect) => effect());
        }
        return output;
    };
    const fire = (name, data) => {
        output.children[1].props[name]({
            pointerId: 1,
            clientX: 200,
            button: 0,
            isPrimary: true,
            currentTarget: handle,
            preventDefault() {},
            stopPropagation() {},
            ...data,
        });
        return render();
    };
    render();
    return {
        render,
        fire,
        updates,
        get captured() {
            return capture;
        },
    };
}

test("lazy drag commits width and resize counter only on release", () => {
    const app = mount({ width: 200, n_resize_end: 5, resizable: { min: 140, max: 260 } });
    app.fire("onPointerDown");
    assert.equal(app.captured, 1);
    const preview = app.fire("onPointerMove", { clientX: 300 });
    assert.equal(preview.props.width, 200);
    assert.equal(preview.children[1].props["aria-valuenow"], 260);
    assert.equal(app.updates.length, 0);
    assert.equal(app.fire("onPointerUp").props.width, 260);
    assert.equal(app.captured, undefined);
    assert.deepEqual(app.updates, [{ width: 260, n_resize_end: 6 }]);
    assert.equal(app.fire("onDoubleClick").props.width, 200);
    assert.deepEqual(app.updates[1], { width: 200, n_resize_end: 7 });
});

test("live drag cancels without changing the committed width", () => {
    const app = mount({ resizable: { lazy: false } });
    app.fire("onPointerDown");
    assert.equal(app.fire("onPointerMove", { clientX: 260 }).props.width, 260);
    assert.equal(app.fire("onKeyDown", { key: "Escape" }).props.width, 200);
    assert.equal(app.captured, undefined);
    assert.equal(app.updates.length, 0);
});

test("lazy guide follows the physical edge and disappears on cancellation", () => {
    for (const [direction, sign] of [
        ["ltr", 1],
        ["rtl", -1],
    ]) {
        const app = mount({}, direction);
        app.fire("onPointerDown");
        const handle = app.fire("onPointerMove", { clientX: 240 }).children[1];
        assert.equal(handle.props["aria-valuenow"], 200 + sign * 40);
        assert.equal(handle.children[0].props.offset, 40);
        const cancelled = app.fire("onKeyDown", { key: "Escape" });
        assert.equal(cancelled.children[1].children[0], false);
        assert.equal(app.captured, undefined);
        assert.equal(app.updates.length, 0);
    }
});

test("RTL keyboard resize respects direction and limits, and collapse preserves width", () => {
    const app = mount({ resizable: { min: 180, step: 10 } }, "rtl");
    assert.equal(app.fire("onKeyDown", { key: "ArrowLeft" }).props.width, 210);
    assert.equal(app.fire("onKeyDown", { key: "End" }).props.width, 420);
    assert.equal(app.fire("onKeyDown", { key: "Home" }).props.width, 180);
    assert.equal(app.render({ collapsed: true }).children[1], false);
    assert.equal(app.render({ collapsed: false }).props.width, 180);
    assert.equal(app.render({ width: 250 }).props.width, 250);
});

test("breaking the responsive breakpoint cancels an in-flight drag", () => {
    const app = mount({ breakpoint: "md" });
    app.fire("onPointerDown");
    app.fire("onPointerMove", { clientX: 230 });
    app.render().props.onBreakpoint(true);
    assert.equal(app.render().children[1], false);
    assert.equal(app.captured, undefined);
    assert.deepEqual(app.updates, [{ breakpointBroken: true }]);
    assert.equal(app.render().props.width, 200);
});
