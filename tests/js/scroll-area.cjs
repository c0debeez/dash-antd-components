const assert = require("node:assert/strict");
const fs = require("node:fs");
const test = require("node:test");
const vm = require("node:vm");
const ts = require("typescript");

function mount(overrides = {}) {
    const slots = [];
    const effects = [];
    const updates = [];
    const commands = [];
    const frames = new Map();
    let cursor = 0;
    let frameId = 0;
    let resizeObserver;
    const viewport = {
        scrollLeft: 0,
        scrollTop: 0,
        clientWidth: 240,
        scrollWidth: 240,
        clientHeight: 100,
        scrollHeight: 300,
        scrollTo(command) {
            commands.push(command);
            if (command.top !== undefined) this.scrollTop = command.top;
            if (command.left !== undefined) this.scrollLeft = command.left;
        },
    };
    let reducedMotion = false;
    const same = (a, b) => a && a.length === b.length && a.every((value, i) => Object.is(value, b[i]));
    const react = {
        useLayoutEffect(effect, deps) {
            return react.useEffect(effect, deps);
        },
        useRef(value) {
            return (slots[cursor++] ??= { current: value });
        },
        useCallback(value, deps) {
            const i = cursor++;
            if (!same(slots[i]?.deps, deps)) slots[i] = { deps, value };
            return slots[i].value;
        },
        useEffect(effect, deps) {
            const i = cursor++;
            if (!same(slots[i]?.deps, deps)) {
                effects.push(() => {
                    slots[i]?.cleanup?.();
                    slots[i] = { deps, cleanup: effect() };
                });
            }
        },
        createElement(tag, props, ...children) {
            return { tag, props, children };
        },
    };
    function load(path, imports) {
        const compiled = ts.transpileModule(fs.readFileSync(path, "utf8"), {
            compilerOptions: {
                module: ts.ModuleKind.CommonJS,
                target: ts.ScriptTarget.ES2020,
                jsx: ts.JsxEmit.React,
                esModuleInterop: true,
            },
        }).outputText;
        const context = {
            exports: {},
            require: (name) => (name === "react" ? react : imports[name]),
            ResizeObserver: class {
                constructor(callback) {
                    this.callback = callback;
                    this.targets = new Set();
                    resizeObserver = this;
                }
                observe(node) {
                    this.targets.add(node);
                }
                disconnect() {
                    this.targets.clear();
                }
            },
            requestAnimationFrame: (callback) => {
                frames.set(++frameId, callback);
                return frameId;
            },
            cancelAnimationFrame: (frame) => frames.delete(frame),
            clearTimeout,
            setTimeout,
            window: { matchMedia: () => ({ matches: reducedMotion }) },
        };
        vm.compileFunction(compiled, Object.keys(context))(...Object.values(context));
        return context.exports;
    }

    const ScrollArea = load("src/components/fragments/ScrollArea.tsx", {
        antd: { theme: { useToken: () => ({ token: { borderRadiusLG: 8 } }) } },
        "utils/dash3": {
            getLoadingState: () => false,
            stringifyId: (id) => (typeof id === "string" ? id : JSON.stringify(id)),
        },
        "utils/dashEvents": load("src/utils/dashEvents.ts", {}),
    }).default;
    const inner = {};
    const props = { id: "content-scroll", setProps: (value) => updates.push(value), ...overrides };
    let root;
    function render(changes = {}) {
        Object.assign(props, changes);
        cursor = 0;
        root = ScrollArea(props);
        root.props.ref.current = viewport;
        root.children[0].props.ref.current = inner;
        effects.splice(0).forEach((effect) => effect());
        return root;
    }
    return {
        root: render(),
        render,
        updates,
        commands,
        viewport,
        resize: () => resizeObserver.callback(),
        runFrames() {
            const callbacks = Array.from(frames.values());
            frames.clear();
            callbacks.forEach((callback) => callback());
        },
        pendingFrames: () => frames.size,
        observedTargets: () => resizeObserver.targets.size,
        prefersReducedMotion: () => {
            reducedMotion = true;
        },
        scroll(top) {
            viewport.scrollTop = top;
            root.props.onScroll();
        },
        unmount() {
            slots.forEach((slot) => slot?.cleanup?.());
        },
    };
}

test("viewport is the native div and preserves caller-supplied root props", () => {
    const area = mount({
        id: { pattern: "scroll", index: 1 },
        className: "page",
        classNames: { root: "viewport", content: "main-content" },
        style: { height: 300 },
        styles: { root: { height: 80, maxWidth: 900 } },
        "aria-label": "Documentation",
    });
    assert.equal(area.root.tag, "div");
    assert.equal(area.root.props.id, '{"pattern":"scroll","index":1}');
    assert.equal(area.root.props.className, "dac-scroll-area viewport page");
    assert.equal(area.root.props["aria-label"], "Documentation");
    assert.equal(area.root.props.style.height, 300);
    assert.equal(area.root.props.style.maxWidth, 900);
    assert.match(area.root.children[0].props.className, /main-content/);
    area.unmount();
});

test("publishes boundary counts only when entering a boundary by scrolling", () => {
    const area = mount({ bottomThreshold: 20 });
    assert.deepEqual(area.updates, [{ atTop: true, atBottom: false }]);
    area.scroll(20);
    area.scroll(182);
    area.scroll(185);
    area.scroll(155);
    area.scroll(190);
    area.scroll(0);
    assert.deepEqual(area.updates, [
        { atTop: true, atBottom: false },
        { atTop: false },
        { atBottom: true, n_bottom_reaches: 1 },
        { atBottom: false },
        { atBottom: true, n_bottom_reaches: 2 },
        { atTop: true, atBottom: false, n_top_reaches: 1 },
    ]);
    area.unmount();
});

test("follows appended content only while pinned and cleans up pending resize work", () => {
    const area = mount({ autoScroll: true });
    assert.equal(area.observedTargets(), 2);
    assert.equal(area.viewport.scrollTop, 200);
    area.viewport.scrollHeight = 360;
    area.resize();
    area.resize();
    assert.equal(area.pendingFrames(), 1);
    area.runFrames();
    assert.equal(area.viewport.scrollTop, 260);
    area.scroll(150);
    area.viewport.scrollHeight = 400;
    area.resize();
    area.runFrames();
    assert.equal(area.viewport.scrollTop, 150);
    area.scroll(300);
    area.viewport.scrollHeight = 500;
    area.resize();
    area.runFrames();
    assert.equal(area.viewport.scrollTop, 400);
    assert.equal(area.updates.filter((update) => update.n_bottom_reaches).length, 1);
    area.resize();
    area.unmount();
    assert.equal(area.observedTargets(), 0);
    assert.equal(area.pendingFrames(), 0);
});

test("scroll commands can repeat by requestId and respect reduced motion", () => {
    const area = mount({ scrollTo: { top: 20, requestId: 1 }, smooth: true });
    assert.equal(area.commands[0].behavior, "smooth");
    area.render({ scrollTo: { top: 20, requestId: 1 } });
    assert.equal(area.commands.length, 1);
    area.prefersReducedMotion();
    area.render({ scrollTo: { top: 20, requestId: 2 } });
    assert.equal(area.commands.length, 2);
    assert.equal(area.commands[1].behavior, "instant");
    area.unmount();
});

test("high-frequency scroll state is opt-in and shares event throttling", () => {
    const area = mount();
    area.scroll(25);
    area.scroll(40);
    assert.equal(area.updates.length, 2);
    area.render({ events: { scroll: { throttle: 1000 } } });
    area.scroll(60);
    area.scroll(80);
    assert.equal(area.updates.length, 3);
    const { eventData, scrollPosition, scrollProgress } = area.updates[2];
    assert.equal(eventData.source, "scroll-area");
    assert.equal(eventData.name, "scroll");
    assert.equal(scrollPosition.scrollTop, 60);
    assert.equal(scrollProgress, 0.3);
    assert.deepEqual(eventData.detail, { position: scrollPosition, progress: scrollProgress });
    area.unmount();
});
