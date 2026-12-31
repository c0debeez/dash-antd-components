const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

// Keep React's real effect ordering and react-countup's restart behavior.
// Only the DOM surface needed by the counter and its viewport observer is simulated.
global.Element = class {
    constructor(tag) {
        this.tagName = this.nodeName = tag.toUpperCase();
        this.ownerDocument = document;
        this.nodeType = 1;
        this.style = {};
        this.namespaceURI = "http://www.w3.org/1999/xhtml";
    }
    setAttribute() {}
    removeAttribute() {}
    addEventListener() {}
    appendChild(child) {
        this.child = child;
        child.parentNode = this;
    }
    removeChild() {
        this.child = null;
    }
};
global.document = { nodeType: 9, createElement: (tag) => new Element(tag), addEventListener() {} };
global.window = { document, HTMLIFrameElement: class {}, addEventListener() {}, removeEventListener() {} };
document.defaultView = window;
let intersect;
global.IntersectionObserver = class {
    constructor(callback) {
        intersect = (isIntersecting) => callback([{ isIntersecting }]);
    }
    observe() {}
    disconnect() {
        intersect = null;
    }
};
let frame;
global.requestAnimationFrame = (callback) => (frame = callback);
global.cancelAnimationFrame = () => (frame = null);

const React = require("react");
const { createRoot } = require("react-dom/client");
const { flushSync } = require("react-dom");
const code = ts.transpileModule(fs.readFileSync("src/components/fragments/CountUp.tsx", "utf8"), {
    compilerOptions: {
        jsx: ts.JsxEmit.ReactJSX,
        esModuleInterop: true,
        module: ts.ModuleKind.CommonJS,
        target: ts.ScriptTarget.ES2022,
    },
}).outputText;
const counter = {};
vm.compileFunction(code, ["require", "exports"])(
    (id) => (id === "utils/dash3" ? { getLoadingState: () => false } : require(id)),
    counter
);

function mount(t, options) {
    const el = new Element("div");
    const root = createRoot(el);
    t.after(() => root.unmount());
    const updates = [];
    const props = { id: "counter", end: 42, duration: 1, setProps: (patch) => updates.push(patch), ...options };
    const render = (patch) => {
        Object.assign(props, patch);
        flushSync(() => root.render(React.createElement(counter.default, { ...props })));
    };
    render();
    return { el, updates, render };
}

test("redraw ignores counter echoes but restarts when the target changes", (t) => {
    const { updates, render } = mount(t, { enableScrollSpy: false, redraw: true });
    assert.deepEqual(updates, [{ n_start: 1 }]);
    render(updates[0]);
    frame(100);
    frame(1100);
    assert.deepEqual(updates, [{ n_start: 1 }, { n_end: 1 }]);
    render(updates[1]);
    assert.equal(updates.length, 2);
    render({ end: 84 });
    assert.deepEqual(updates[2], { n_start: 2 });
});

test("default scroll spy publishes both lifecycle counters exactly once", async (t) => {
    const { el, updates, render } = mount(t);
    assert.deepEqual(updates, []);
    intersect(true);
    await new Promise((resolve) => setTimeout(resolve, 0));
    assert.equal(intersect, null);
    assert.deepEqual(updates, [{ n_start: 1 }]);
    render(updates[0]);
    frame(100);
    frame(1100);
    assert.equal(el.child.innerHTML, "42");
    assert.deepEqual(updates, [{ n_start: 1 }, { n_end: 1 }]);
});

test("leaving cancels pending starts and repeat mode restarts on re-entry", async (t) => {
    const { updates } = mount(t, { scrollSpyOnce: false, delay: 0 });
    const tick = () => new Promise((resolve) => setTimeout(resolve, 0));
    intersect(true);
    intersect(false);
    await tick();
    assert.deepEqual(updates, []);
    intersect(true);
    await tick();
    intersect(false);
    intersect(true);
    await tick();
    assert.deepEqual(updates, [{ n_start: 1 }, { n_start: 2 }]);
});
