const assert = require("node:assert/strict");
const { readFileSync } = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

const runtime = ts.transpileModule(readFileSync("src/components/fragments/chartTooltip.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS },
}).outputText;
const context = { exports: {} };
vm.runInNewContext(runtime, context);
const { observeChartTooltip, tooltipOffset, usesNativeTooltipBounds } = context.exports;

const bounds = { left: 8, top: 8, right: 192, bottom: 92 };
const offset = (left, top, width = 40, height = 30) =>
    JSON.stringify(tooltipOffset({ left, top, right: left + width, bottom: top + height }, bounds));

test("clamps all four edges, preserving native placement when it fits", () => {
    assert.equal(offset(40, 40), '{"x":0,"y":0}');
    assert.equal(offset(-12, -12), '{"x":20,"y":20}');
    assert.equal(offset(185, 90), '{"x":-33,"y":-28}');
    assert.equal(offset(40, 40, 240, 120), '{"x":-32,"y":-32}');
});

test("respects explicit G2 interaction bounds and mount, including nested views", () => {
    assert.equal(usesNativeTooltipBounds({ interaction: { tooltip: { shared: true, position: "left" } } }), false);
    assert.equal(usesNativeTooltipBounds({ interaction: { tooltip: { bounding: { x: 0 } } } }), true);
    assert.equal(usesNativeTooltipBounds({ children: [{ interaction: { tooltip: { mount: "body" } } }] }), true);
});

test("coalesces positioning, clamps to the scroll host, and removes listeners", () => {
    const chart = {};
    const style = {};
    const rect = (left, top, width, height) => ({
        left,
        top,
        width,
        height,
        right: left + width,
        bottom: top + height,
    });
    const tooltip = {
        style,
        closest: () => chart,
        getBoundingClientRect() {
            const [x, y] = (style.translate || "0px 0px").split(" ").map(parseFloat);
            return rect(155 + x, 74 + y, 40, 30);
        },
    };
    const listeners = new Map();
    const frames = new Map();
    let nextFrame = 0;
    const view = {
        getComputedStyle: (element) =>
            element === scrollHost
                ? { overflowX: "auto", overflowY: "auto" }
                : { overflowX: "visible", overflowY: "visible" },
        addEventListener: (name, listener) => listeners.set(name, listener),
        removeEventListener: (name, listener) => {
            assert.equal(listeners.get(name), listener);
            listeners.delete(name);
        },
        requestAnimationFrame: (fn) => frames.set(++nextFrame, fn) && nextFrame,
        cancelAnimationFrame: (id) => frames.delete(id),
    };
    const body = {};
    const scrollHost = {
        parentElement: body,
        getBoundingClientRect: () => rect(5, 5, 180, 90),
        clientLeft: 0,
        clientTop: 0,
        clientWidth: 180,
        clientHeight: 90,
    };
    const root = {
        isConnected: true,
        ownerDocument: { defaultView: view, body, documentElement: { clientWidth: 200, clientHeight: 100 } },
        parentElement: scrollHost,
        closest: () => chart,
        querySelectorAll: () => [tooltip],
        getBoundingClientRect: () => rect(5, 5, 180, 90),
    };
    const flush = () => {
        const callbacks = [...frames.values()];
        frames.clear();
        callbacks.forEach((fn) => fn());
    };
    const runtime = observeChartTooltip(root, "viewport", 8, () => false);
    runtime.schedule();
    runtime.schedule();
    assert.equal(frames.size, 1);
    flush();
    assert.equal(style.translate, "-18px -17px");
    assert.equal(style.maxHeight, "74px");
    listeners.get("scroll")();
    flush();
    assert.equal(style.translate, "-18px -17px");
    runtime.schedule();
    runtime.disconnect();
    assert.equal(frames.size, 0);
    assert.equal(listeners.size, 0);
});
