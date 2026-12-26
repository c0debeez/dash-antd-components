const assert = require("node:assert/strict");
const fs = require("node:fs");
const { test } = require("node:test");
const { setImmediate: flush } = require("node:timers/promises");
const vm = require("node:vm");
const ts = require("typescript");

// Compile the actual chart modules, keeping browser and engine dependencies local to this suite.
function load(name, imports) {
    const filename = "src/components/fragments/chart/" + name + ".ts";
    const { outputText } = ts.transpileModule(fs.readFileSync(filename, "utf8"), {
        compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, esModuleInterop: true },
    });
    const exports = {};
    const resolve = (id) => imports[id] ?? require(id);
    vm.compileFunction(outputText, ["exports", "require", "ResizeObserver", "document"], { filename })(
        exports,
        resolve,
        class {},
        { getElementById: () => null }
    );
    return exports;
}

class FakeChart {
    handlers = new Map();
    spec = {};
    calls = [];
    on(name, callback) {
        this.handlers.set(name, callback);
    }
    off(name, callback) {
        if (this.handlers.get(name) === callback) this.handlers.delete(name);
    }
    emit(name, event) {
        this.handlers.get(name)?.(event);
    }
    getContext() {
        return { canvas: { getConfig: () => this.spec } };
    }
    attr(key, value) {
        if (value === undefined) delete this.spec[key];
        else this.spec[key] = value;
        return this;
    }
    options(spec) {
        if (!spec) return this.spec;
        Object.assign(this.spec, spec);
        return this;
    }
    clear(listeners) {
        this.calls.push(["clear", listeners]);
    }
    render() {
        this.calls.push(["render", this.spec.data[0].x, this.spec.width]);
        return this.work?.();
    }
    changeData(data) {
        this.calls.push(["changeData", data[0].x]);
        this.spec.data = data;
        return this.work?.();
    }
    destroy() {
        this.calls.push(["destroy"]);
    }
}

const empty = () => ({});
const identity = (value) => value;
const imports = {
    "@antv/g2": {
        Runtime: FakeChart,
        extend: (Runtime) => Runtime,
        stdlib: empty,
        PLOT_CLASS_NAME: "plot",
        ChartEvent: { BEFORE_CHANGE_SIZE: "beforechangesize", AFTER_CHANGE_SIZE: "afterchangesize" },
    },
    "@antv/g2-extension-plot": { plotlib: empty },
    "@antv/g2-extension-ava": { Auto: class {} },
    "@antv/g2/esm/theme/index": { Classic: empty, ClassicDark: empty },
    "utils/antd": { sanitizeForDash: identity },
    "utils/funcs": { resolveProp: identity },
    "utils/visualizationTheme": { getVisualizationColorScheme: () => "light" },
    "utils/visualizationFonts": { resolveVisualizationFonts: identity },
    "utils/browserDownload": {},
    "../chartImageExport": {},
    "../chartTooltip": {},
    "../chartTheme": {},
};
const options = load("options", imports);
const events = load("events", { ...imports, "./options": options });
const { ChartRuntime } = load("runtime", { ...imports, "./options": options, "./events": events });

function config(x, overrides = {}) {
    return {
        options: { type: "interval", data: [{ x }], ...overrides },
        token: {},
        defaultTheme: options.getDefaultTheme({}),
        responsive: "auto",
        imageExport: false,
        layoutSignal: 0,
        optionsSignal: x,
    };
}

function setup(t, initial = config(1)) {
    t.mock.timers.enable({ apis: ["setTimeout"] });
    const container = { clientWidth: 400, clientHeight: 200 };
    const context = { component: "Chart", id: "test", props: {}, chart: null };
    const selections = [];
    const published = [];
    const callbacks = {
        getOptions: () => ({ maxItems: 2 }),
        onSelection: (value) => selections.push(value),
        emit: (name, kind, detail) => published.push({ name, kind, detail }),
        emitLazy(name, kind, factory) {
            const detail = factory();
            if (detail !== undefined) callbacks.emit(name, kind, detail);
        },
    };
    const runtime = new ChartRuntime(container, initial, callbacks, context);
    const resize = async (width, height = 200) => {
        container.clientWidth = width;
        container.clientHeight = height;
        runtime.resize(width, height);
        t.mock.timers.tick(75);
        await flush();
    };
    return { runtime, initial, chart: context.chart, context, container, resize, selections, published };
}

test("pending updates coalesce but cannot overtake an in-flight render", async (t) => {
    const { runtime, chart, initial } = setup(t);
    assert.deepEqual(chart.calls, []);
    const gate = Promise.withResolvers();
    chart.work = () => gate.promise;
    const first = runtime.update(initial);
    await flush();
    const second = runtime.update(config(2));
    const latest = runtime.update(config(3));
    await flush();
    assert.deepEqual(chart.calls, [
        ["clear", false],
        ["render", 1, 400],
    ]);
    gate.resolve();
    await Promise.all([first, second, latest]);
    assert.deepEqual(chart.calls, [
        ["clear", false],
        ["render", 1, 400],
        ["changeData", 3],
    ]);
});

test("export waits for rendering and reports failure without blocking the next update", async (t) => {
    const { runtime, chart, initial } = setup(t);
    const gate = Promise.withResolvers();
    chart.work = () => gate.promise;
    const first = runtime.update(initial);
    await flush();
    const failure = new Error("canvas unavailable");
    const rasterize = t.mock.fn(() => {
        throw failure;
    });
    imports["../chartImageExport"].rasterizeChart = rasterize;
    t.after(() => delete imports["../chartImageExport"].rasterizeChart);
    const exporting = assert.rejects(
        runtime.exportImage({}, () => true),
        failure
    );
    const next = runtime.update(config(2));
    await flush();
    assert.equal(rasterize.mock.callCount(), 0);
    gate.resolve();
    await Promise.all([first, exporting, next]);
    assert.equal(rasterize.mock.callCount(), 1);
    assert.deepEqual(chart.calls.at(-1), ["changeData", 2]);
});

test("destroy detaches listeners, cancels resize and invalidates queued work", async (t) => {
    const { runtime, chart, initial, context, published } = setup(t);
    await runtime.update(initial);
    const gate = Promise.withResolvers();
    chart.work = () => gate.promise;
    const running = runtime.update(config(2));
    await flush();
    const pending = runtime.update(config(3));
    runtime.resize(500, 200);
    runtime.destroy();
    gate.resolve();
    t.mock.timers.tick(75);
    await Promise.all([running, pending]);
    await flush();
    assert.equal(context.chart, null);
    assert.equal(chart.handlers.size, 0);
    assert.deepEqual(chart.calls.slice(2), [["changeData", 2], ["destroy"]]);
    assert.deepEqual(published, []);
});

test("hidden containers defer both full and incremental updates until visible", async (t) => {
    const { runtime, chart, initial, container, resize } = setup(t);
    container.clientWidth = 0;
    await runtime.update(initial);
    assert.deepEqual(chart.calls, []);
    await resize(400);
    assert.equal(chart.spec.autoFit, false);
    await resize(400, 0);
    await runtime.update(config(2));
    await runtime.update(config(3));
    assert.deepEqual(chart.calls, [
        ["clear", false],
        ["render", 1, 400],
    ]);
    await resize(400);
    assert.deepEqual(chart.calls.slice(2), [["changeData", 3]]);
});

test("only changed root data with unchanged structure qualifies for changeData", () => {
    const a = config(1).options;
    const b = config(2).options;
    const nested = { children: [{ children: [{ data: [] }] }] };
    assert.equal(options.canChangeData(a, b), true);
    for (const [prev, next] of [
        [null, b],
        [a, config(1).options],
        [{ type: a.type }, b],
        [a, { type: b.type }],
        [a, { ...b, encode: { x: "x" } }],
        [
            { ...a, type: "auto" },
            { ...b, type: "auto" },
        ],
        [
            { ...a, ...nested },
            { ...b, ...nested },
        ],
    ])
        assert.equal(options.canChangeData(prev, next), false);
});

test("G2 receives private data; changes to layout or measured size force a full update", async (t) => {
    const { runtime, initial, chart, container } = setup(t);
    await runtime.update(initial);
    chart.spec.data[0].x = 99;
    assert.equal(initial.options.data[0].x, 1);
    const next = config(2);
    await runtime.update(next);
    chart.spec.data[0].x = 99;
    assert.equal(next.options.data[0].x, 2);
    container.clientWidth = 600;
    await runtime.update(config(3));
    await runtime.update({ ...config(4), layoutSignal: 1, imageExport: true });
    assert.deepEqual(chart.calls.slice(2), [
        ["changeData", 2],
        ["clear", false],
        ["render", 3, 600],
        ["clear", false],
        ["render", 4, 600],
    ]);
    assert.equal(chart.spec.marginRight, 30);
});

for (const operation of ["render", "changeData", "resize"]) {
    test(operation + " failure suppresses same-size retries and recovers with a full render", async (t) => {
        const { runtime, chart, initial, resize, published } = setup(t);
        const log = t.mock.method(console, "error", () => {});
        if (operation !== "render") await runtime.update(initial);
        const error = new Error(operation);
        chart.work = () => Promise.reject(error);
        if (operation === "resize") await resize(500);
        else await runtime.update(operation === "render" ? initial : config(2));
        assert.equal(log.mock.callCount(), 1);
        assert.equal(log.mock.calls[0].arguments[1], error);
        assert.deepEqual(published, []);
        chart.work = undefined;
        const before = chart.calls.length;
        await resize(operation === "resize" ? 500 : 400);
        assert.equal(chart.calls.length, before);
        await resize(600);
        await runtime.update(config(3));
        assert.deepEqual(chart.calls.slice(before), [
            ["clear", false],
            ["render", operation === "changeData" ? 2 : 1, 600],
            ["changeData", 3],
        ]);
    });
}

test("resize debounces for 75ms and publishes distinct logical viewport sizes", async (t) => {
    const { runtime, initial, chart, published, container } = setup(t);
    await runtime.update(initial);
    container.clientWidth = 500;
    runtime.resize(500, 200);
    t.mock.timers.tick(50);
    container.clientWidth = 600;
    runtime.resize(600, 200);
    t.mock.timers.tick(74);
    await flush();
    assert.equal(chart.calls.length, 2);
    t.mock.timers.tick(1);
    await flush();
    assert.deepEqual(chart.calls.slice(2), [["render", 1, 600]]);
    chart.emit("afterchangesize");
    assert.equal(published.length, 1);
    const { timestamp, ...bounds } = published[0].detail;
    assert.equal(typeof timestamp, "number");
    assert.deepEqual(bounds, { width: 600, height: 200, autoFit: true });
    assert.equal(published[0].kind, "viewport");
});

test("element identity survives layout-only updates; new options clear selection once", async (t) => {
    const { runtime, initial, chart, selections } = setup(t);
    await runtime.update(initial);
    const row = { target: {}, data: { data: { x: 1 } } };
    chart.emit("element:select", row);
    chart.emit("element:select", { ...row, target: {} });
    assert.equal(selections[1].count, 2);
    await runtime.update({ ...initial, imageExport: true, layoutSignal: 1 });
    assert.deepEqual(chart.calls.slice(2), [["render", 1, 400]]);
    chart.emit("element:unselect", row);
    assert.equal(selections[2].count, 1);
    await runtime.update(config(2));
    await runtime.update(config(3));
    assert.deepEqual(selections.slice(3), [null]);
    chart.emit("element:select", row);
    assert.equal(selections.at(-1).count, 1);
});

test("single selection removes the leading click but preserves equal rows and total count", async (t) => {
    const single = config(1, { interaction: { elementSelect: { single: true } } });
    const { runtime, chart, selections, published } = setup(t, single);
    await runtime.update(single);
    chart.emit("element:select", { data: { data: [{ x: 0 }, { x: 1 }, { x: 1 }, { x: 2 }] } });
    const expected = { data: [{ x: 1 }, { x: 1 }], count: 3, truncated: true };
    assert.deepEqual(published[0], { name: "element:select", kind: "selection", detail: expected });
    const { timestamp, ...state } = selections[0];
    assert.equal(typeof timestamp, "number");
    assert.deepEqual(state, { mode: "element", ...expected });
    chart.emit("element:unselect", { data: { data: [{ x: 0 }] } });
    assert.equal(selections[1], null);
});

test("plot clicks require a plot target and fall back to finite coordinates per axis", async (t) => {
    const { runtime, initial, chart, published } = setup(t);
    await runtime.update(initial);
    const event = { client: { x: 0, y: NaN }, offsetX: 5, offsetY: 8, data: { data: { x: 1 } } };
    chart.emit("plot:click", { ...event, target: { className: "mark" } });
    chart.emit("plot:click", { ...event, target: { className: "plot" } });
    assert.deepEqual(published, [
        {
            name: "plot:click",
            kind: "pointer",
            detail: { datum: { x: 1 }, pointer: { x: 0, y: 8 } },
        },
    ]);
});

test("brush state carries bounds and removal clears it only once", async (t) => {
    const { runtime, initial, chart, selections } = setup(t);
    await runtime.update(initial);
    const selection = [
        [0, 1],
        [2, 3],
    ];
    chart.emit("brushAxis:highlight", { data: { data: [{ x: 1 }], selection } });
    assert.equal(selections[0].mode, "axis");
    assert.deepEqual(selections[0].selection, selection);
    chart.emit("brushAxis:remove");
    chart.emit("brushAxis:remove");
    assert.deepEqual(selections.slice(1), [null]);
});
