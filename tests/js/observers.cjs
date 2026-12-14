const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

function harness() {
    const elements = new Map();
    const mutations = [];
    const intersections = [];
    const resizes = [];
    const timers = new Map();
    const frames = new Map();
    let now = 0;
    let timerId = 0;
    let frameId = 0;
    let effects = [];
    const getElement = (id) => elements.get(id) ?? null;

    class Observer {
        constructor(callback, options, collection) {
            this.callback = callback;
            this.options = options;
            collection.push(this);
        }
        observe(target, options) {
            this.target = target;
            this.observeOptions = options;
        }
        disconnect() {
            this.disconnected = true;
        }
    }
    const context = {
        document: { documentElement: {}, getElementById: getElement },
        getComputedStyle: () => ({ writingMode: "vertical-rl" }),
        performance: { now: () => now },
        MutationObserver: class extends Observer {
            constructor(fn) {
                super(fn, undefined, mutations);
            }
        },
        window: {
            ResizeObserver: class extends Observer {
                constructor(fn) {
                    super(fn, undefined, resizes);
                }
            },
            IntersectionObserver: class extends Observer {
                constructor(fn, options) {
                    super(fn, options, intersections);
                }
            },
            requestAnimationFrame: (fn) => (frames.set(++frameId, fn), frameId),
            cancelAnimationFrame: (id) => frames.delete(id),
            setTimeout: (fn, delay) => (timers.set(++timerId, { fn, at: now + delay }), timerId),
            clearTimeout: (id) => timers.delete(id),
        },
    };
    const react = {
        createElement: (type, props, children) => ({ type, props, children }),
        Fragment: Symbol("Fragment"),
        useEffect: (effect) => effects.push(effect),
        useRef: (current) => ({ current }),
    };
    const loaded = {};
    function load(path) {
        const compiled = ts.transpileModule(fs.readFileSync(path, "utf8"), {
            fileName: path,
            compilerOptions: {
                module: ts.ModuleKind.CommonJS,
                jsx: ts.JsxEmit.React,
                target: ts.ScriptTarget.ES2020,
                esModuleInterop: true,
            },
        }).outputText;
        const exports = {};
        vm.runInNewContext(
            compiled,
            {
                ...context,
                exports,
                require(id) {
                    if (id === "react") return react;
                    if (id === "utils/observerTargets") return (loaded[id] ??= load("src/utils/observerTargets.ts"));
                    if (id === "utils/dash3") return (loaded[id] ??= load("src/utils/dash3.ts"));
                    if (id === "utils/object") return (loaded[id] ??= load("src/utils/object.ts"));
                    throw new Error(id);
                },
            },
            { filename: path }
        );
        return exports;
    }
    return {
        elements,
        mutations,
        intersections,
        resizes,
        timers,
        frames,
        tick(ms = 0) {
            now += ms;
            for (const [id, timer] of timers) {
                if (timer.at > now) continue;
                timers.delete(id);
                timer.fn();
            }
            for (const [id, frame] of Array.from(frames)) {
                frames.delete(id);
                frame();
            }
        },
        mutate() {
            mutations.filter((observer) => !observer.disconnected).forEach((observer) => observer.callback());
        },
        mount(name, props) {
            const updates = [];
            const component = load(`src/components/utilities/${name}.tsx`).default;
            const output = component({
                ...props,
                setProps: (update) => updates.push(JSON.parse(JSON.stringify(update))),
            });
            if (output.type === "div") output.props.ref.current = {};
            const cleanup = effects.map((effect) => effect());
            effects = [];
            return { updates, output, unmount: () => cleanup.forEach((fn) => fn?.()) };
        },
    };
}

test("resize observes concrete pattern IDs and rebinds only to new targets", () => {
    const h = harness();
    const id = '{"index":3,"type":"pane"}';
    const component = h.mount("ResizeObserver", { target: { type: "pane", index: 3 }, children: "unwrapped" });
    assert.equal(component.output.children, "unwrapped");
    assert.notEqual(component.output.type, "div");
    assert.equal(h.resizes.length, 0);
    h.elements.set(id, {});
    h.mutate();
    assert.equal(h.resizes.length, 1);
    const first = h.resizes[0];
    h.mutate();
    assert.equal(h.resizes.length, 1);
    first.callback([{ contentRect: { width: 30, height: 5 } }]);
    h.tick();
    assert.deepEqual(component.updates, [{ width: 30, height: 5, size: { width: 30, height: 5 }, n_resizes: 0 }]);
    first.callback([{ contentRect: { width: 42, height: 5 } }]);
    h.elements.set(id, {});
    h.mutate();
    assert.equal(first.disconnected, true);
    h.tick(100);
    assert.equal(component.updates.length, 1);
    assert.equal(h.resizes[1].target, h.elements.get(id));
    component.unmount();
    assert.equal(h.resizes[1].disconnected, true);
    assert.equal(h.mutations[0].disconnected, true);
});

test("resize reports physical border-box axes, zero sizes and one final throttled update", () => {
    const h = harness();
    const { updates, output, unmount } = h.mount("ResizeObserver", {
        id: "box",
        children: "wrapped",
        box: "border-box",
        throttle: 100,
        precision: 1,
        "aria-label": "Size",
    });
    const observer = h.resizes[0];
    const resize = (inlineSize, blockSize) => observer.callback([{ borderBoxSize: [{ inlineSize, blockSize }] }]);
    assert.equal(output.props.id, "box");
    assert.equal(output.props["aria-label"], "Size");
    assert.equal(observer.observeOptions.box, "border-box");
    resize(10.11, 50.15);
    h.tick();
    resize(20, 60);
    h.tick(40);
    resize(0, 0);
    h.tick(59);
    assert.equal(updates.length, 1);
    h.tick(1);
    resize(0, 0);
    h.tick(100);
    resize(9, 9);
    unmount();
    assert.equal(h.frames.size + h.timers.size, 0);
    assert.deepEqual(updates, [
        { width: 50.2, height: 10.1, size: { width: 50.2, height: 10.1 }, n_resizes: 0 },
        { width: 0, height: 0, size: { width: 0, height: 0 }, n_resizes: 1 },
    ]);
});

test("intersection waits for its root and resets baseline on replacement", () => {
    const h = harness();
    const { updates, unmount } = h.mount("IntersectionObserver", {
        target: "item",
        root: "scroll",
        threshold: [0.8, 0.5],
    });
    h.elements.set("item", {});
    h.mutate();
    assert.equal(h.intersections.length, 0);
    h.elements.set("scroll", {});
    h.mutate();
    const first = h.intersections[0];
    assert.equal(first.options.root, h.elements.get("scroll"));
    assert.equal(first.options.threshold.join(","), "0.5,0.8");
    first.callback([
        { isIntersecting: true, intersectionRatio: 0.1 },
        { isIntersecting: true, intersectionRatio: 0.8 },
        { isIntersecting: true, intersectionRatio: 0.8 },
        { isIntersecting: false, intersectionRatio: 0 },
    ]);
    h.elements.set("scroll", {});
    h.mutate();
    first.callback([{ isIntersecting: true, intersectionRatio: 1 }]);
    h.intersections[1].callback([{ isIntersecting: true, intersectionRatio: 1 }]);
    assert.deepEqual(updates, [
        { inView: false, intersectionRatio: 0.1, n_enters: 0, n_leaves: 0 },
        { inView: true, intersectionRatio: 0.8, n_enters: 1, n_leaves: 0 },
        { inView: false, intersectionRatio: 0, n_enters: 1, n_leaves: 1 },
        { inView: true, intersectionRatio: 1, n_enters: 1, n_leaves: 1 },
    ]);
    unmount();
    assert.equal(h.intersections[1].disconnected, true);
});

test("resize debounce resets the timer and publishes only the final measurement", () => {
    const h = harness();
    const { updates, unmount } = h.mount("ResizeObserver", {
        children: "item",
        debounce: 25,
        throttle: 0,
    });
    const resize = (width) => h.resizes[0].callback([{ contentRect: { width, height: 10 } }]);
    resize(20);
    h.tick(15);
    resize(25);
    h.tick(24);
    assert.equal(updates.length, 0);
    h.tick(1);
    assert.deepEqual(updates, [{ width: 25, height: 10, size: { width: 25, height: 10 }, n_resizes: 0 }]);
    unmount();
});

test("intersection once disconnects even when the initial measurement is already in view", () => {
    const h = harness();
    const { updates, unmount } = h.mount("IntersectionObserver", { children: "item", once: true });
    const observer = h.intersections[0];
    observer.callback([
        { isIntersecting: true, intersectionRatio: 0.5 },
        { isIntersecting: false, intersectionRatio: 0 },
    ]);
    assert.equal(observer.disconnected, true);
    assert.deepEqual(updates, [{ inView: true, intersectionRatio: 0.5, n_enters: 0, n_leaves: 0 }]);
    unmount();
});
