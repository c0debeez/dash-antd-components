const assert = require("node:assert/strict");
const vm = require("node:vm");
const bundleSource = require("./bundle-source.cjs");

const noUpdate = {};
const window = { dash_clientside: { no_update: noUpdate } };
for (const file of ["table-drag-rows.js", "table-drag-columns.js"]) {
    const source = bundleSource(file);
    vm.runInNewContext(source, { window });
}

const sortable = (id, index) => ({
    type: "Sortable",
    namespace: "dash_antd_components",
    props: { sortableId: id, index },
});
const rows = ["a", "b", "c"].map((key, index) => ({ key, name: sortable(key, index) }));
const handleRows = ["a", "b", "c"].map((key, index) => ({ key, sort: sortable(key, index) }));
const columns = ["a", "b", "c"].map((key, index) => ({ key, title: sortable(key, index) }));
const event = (sourceId, targetId, canceled = false) => ({
    type: "dragEnd",
    canceled,
    source: { id: sourceId },
    target: targetId == null ? null : { id: targetId },
});

for (const [items, field, reorder] of [
    [rows, "name", window.dash_clientside.docs.reorderTableRows],
    [handleRows, "sort", window.dash_clientside.docs.reorderTableRows],
    [columns, "title", window.dash_clientside.docs.reorderTableColumns],
]) {
    const result = reorder(event("a", "c"), items);
    assert.deepEqual(Array.from(result, (item) => item.key), ["b", "c", "a"]);
    assert.deepEqual(Array.from(result, (item) => item[field].props.index), [0, 1, 2]);
    assert.deepEqual(Array.from(items, (item) => item.key), ["a", "b", "c"]);
    assert.equal(items[0][field].props.index, 0);
    assert.equal(reorder(event("a", "a"), items), noUpdate);
    assert.equal(reorder(event("a", null), items), noUpdate);
    assert.equal(reorder(event("a", "missing"), items), noUpdate);
    assert.equal(reorder(event("a", "c", true), items), noUpdate);
    assert.equal(reorder({ type: "dragMove" }, items), noUpdate);
    const optimisticEvent = event("a", "a");
    optimisticEvent.source.index = 2;
    assert.deepEqual(Array.from(reorder(optimisticEvent, items), (item) => item.key), ["b", "c", "a"]);
}

class Element {}
const handlers = new Map();
const frames = [];
const cells = [{ id: "a" }, { id: "b" }];
const headers = ["a", "b"].map((id) => ({ querySelector: () => ({ dataset: { dndSortable: id } }) }));
const row = {
    isConnected: true,
    cells,
    append(...ordered) {
        this.cells.splice(0, this.cells.length, ...ordered);
    },
};
const table = Object.assign(new Element(), {
    isConnected: true,
    querySelectorAll(selector) {
        return selector.includes("thead") ? headers : [row];
    },
});
const handle = Object.assign(new Element(), {
    closest(selector) {
        return selector.includes("[data-dnd-sortable]") ? this : table;
    },
});
const previewWindow = {
    dash_clientside: { no_update: noUpdate },
    addEventListener(type, handler) {
        handlers.set(type, handler);
    },
    removeEventListener(type) {
        handlers.delete(type);
    },
};
const previewDocument = { addEventListener: (type, handler) => handlers.set(type, handler) };
const columnSource = bundleSource("table-drag-columns.js");
vm.runInNewContext(columnSource, {
    window: previewWindow,
    document: previewDocument,
    Element,
    performance: { now: () => 100 },
    requestAnimationFrame: (handler) => frames.push(handler),
});
handlers.get("pointerdown")({ target: handle });
headers.reverse();
frames.shift()(100);
assert.deepEqual(cells.map((cell) => cell.id), ["b", "a"]);
handlers.get("pointerup")();
frames.shift()(400);
assert.deepEqual(cells.map((cell) => cell.id), ["b", "a"]);
frames.shift()(601);
assert.equal(frames.length, 0);

console.log("Table clientside sorting tests passed");
