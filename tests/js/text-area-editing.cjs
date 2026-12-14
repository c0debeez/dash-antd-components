const { test } = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const ts = require("typescript");

const compiled = ts.transpileModule(
    fs.readFileSync("src/components/fragments/async/dataEntry/textAreaEditing.ts", "utf8"),
    { compilerOptions: { module: ts.ModuleKind.CommonJS } }
).outputText;
const { clampSelection, getInsertion, matchesSubmit } = (() => {
    const exports = {};
    new Function("exports", compiled)(exports);
    return exports;
})();

test("shortcuts distinguish legacy Enter, modified Enter and newline", () => {
    const enter = { key: "Enter" };
    assert.equal(matchesSubmit(undefined, { ...enter, shiftKey: true }), true);
    assert.equal(matchesSubmit("enter", enter), true);
    assert.equal(matchesSubmit("enter", { ...enter, shiftKey: true }), false);
    assert.equal(matchesSubmit("ctrl+enter", { ...enter, ctrlKey: true }), true);
    assert.equal(matchesSubmit("ctrl+enter", { ...enter, ctrlKey: true, altKey: true }), false);
    assert.equal(matchesSubmit("none", enter), false);
    assert.equal(matchesSubmit("enter", { key: "Escape" }), false);
});

test("mod+enter follows the host platform", (t) => {
    const old = Object.getOwnPropertyDescriptor(globalThis, "navigator");
    t.after(() => {
        if (old) Object.defineProperty(globalThis, "navigator", old);
        else delete globalThis.navigator;
    });
    for (const platform of ["MacIntel", "Win32"]) {
        Object.defineProperty(globalThis, "navigator", { configurable: true, value: { platform } });
        assert.equal(matchesSubmit("mod+enter", { key: "Enter", metaKey: true }), platform === "MacIntel");
        assert.equal(matchesSubmit("mod+enter", { key: "Enter", ctrlKey: true }), platform === "Win32");
    }
});

test("insertion respects the selection, newline normalization and UTF-16 limits", () => {
    const input = { value: "abcde", selectionStart: 1, selectionEnd: 4, maxLength: 6 };
    assert.deepEqual(getInsertion(input, { text: "x\r\nyz!" }), {
        range: { start: 1, end: 4 },
        replacement: "x\nyz",
    });
    assert.deepEqual(getInsertion(input, { text: "🙂", position: "end" }), {
        range: { start: 5, end: 5 },
        replacement: "",
    });
    assert.deepEqual(getInsertion({ ...input, maxLength: -1 }, { text: "hi", position: "start" }), {
        range: { start: 0, end: 0 },
        replacement: "hi",
    });
    assert.deepEqual(clampSelection(10, -3, 5), { start: 0, end: 5 });
    assert.equal(clampSelection(NaN, 5, 5), undefined);
});
