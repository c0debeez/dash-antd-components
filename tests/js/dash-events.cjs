const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");

const slots = [];
let cursor = 0;
let effects = [];
let now = 1000;
let timerId = 0;
const timers = new Map();
const same = (a, b) => a && a.length === b.length && a.every((value, index) => Object.is(value, b[index]));
const react = {
    useRef(value) { return slots[cursor++] ??= { current: value }; },
    useCallback(value, deps) {
        const index = cursor++;
        if (!same(slots[index]?.deps, deps)) slots[index] = { deps, value };
        return slots[index].value;
    },
    useLayoutEffect(effect, deps) { react.useEffect(effect, deps); },
    useEffect(effect, deps) {
        const index = cursor++;
        if (!same(slots[index]?.deps, deps)) effects.push(() => {
            slots[index]?.cleanup?.();
            slots[index] = { deps, cleanup: effect() };
        });
    },
};
const compiled = ts.transpileModule(fs.readFileSync("src/utils/dashEvents.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
}).outputText;
const context = {
    exports: {}, require: () => react,
    Date: { now: () => now },
    setTimeout: (callback, delay) => { timers.set(++timerId, { callback, at: now + delay }); return timerId; },
    clearTimeout: id => timers.delete(id),
};
vm.compileFunction(compiled, Object.keys(context))(...Object.values(context));
const updates = [];
function render(events) {
    cursor = 0;
    const publisher = context.exports.useDashEventPublisher("g2", events, value => updates.push(value));
    effects.splice(0).forEach(effect => effect());
    return publisher;
}
function advance(delay) {
    now += delay;
    for (const [id, timer] of timers) if (timer.at <= now) { timers.delete(id); timer.callback(); }
}
let conversions = 0;
const detail = value => () => { conversions++; return { value }; };
let publisher = render(undefined);
for (let i = 0; i < 1000; i++) publisher.emitLazy("hover", "pointer", detail(i));
assert.equal(conversions, 0);
publisher = render({ hover: { throttle: 50 } });
for (let i = 0; i < 1000; i++) publisher.emitLazy("hover", "pointer", detail(i));
assert.equal(conversions, 1);
assert.equal(updates.length, 1);
advance(50);
publisher.emitLazy("hover", "pointer", detail("next"));
assert.equal(conversions, 2);
publisher = render({ hover: { debounce: 20 } });
publisher.emitLazy("hover", "pointer", detail("old"));
publisher.emitLazy("hover", "pointer", detail("latest"));
assert.equal(conversions, 2);
advance(20);
assert.equal(conversions, 3);
assert.equal(updates.at(-1).eventData.detail.value, "latest");
assert.equal(updates.at(-1).eventData.sequence, 3);
publisher.emitLazy("hover", "pointer", detail("cancelled"));
publisher.cancelPending("hover");
advance(20);
assert.equal(conversions, 3);
assert.equal(timers.size, 0);
publisher.emitLazy("hover", "pointer", detail("unsubscribed"));
publisher = render(undefined);
advance(20);
assert.equal(conversions, 3);
assert.equal(timers.size, 0);
publisher = render({ hover: { debounce: 20 } });
publisher.emitLazy("hover", "pointer", detail("pending"));
publisher = render({ hover: true });
publisher.emitLazy("hover", "pointer", detail("immediate"));
advance(20);
assert.equal(conversions, 4);
assert.equal(updates.at(-1).eventData.detail.value, "immediate");
publisher = render({ hover: { debounce: 20 } });
publisher.emitLazy("hover", "pointer", detail("unmounted"));
publisher.reset();
assert.equal(timers.size, 0);
publisher.emitLazy("hover", "pointer", detail("unmounted"));
slots.forEach(slot => slot?.cleanup?.());
advance(20);
assert.equal(conversions, 4);
assert.equal(timers.size, 0);
console.log("Lazy event, throttle, debounce, unsubscribe and unmount contracts passed");
