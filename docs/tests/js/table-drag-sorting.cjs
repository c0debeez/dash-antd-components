const assert = require("node:assert/strict");
const vm = require("node:vm");
const bundleSource = require("./bundle-source.cjs");

const noUpdate = {};
const window = { dash_clientside: { no_update: noUpdate } };
for (const file of ["dnd-sort-order.js", "dnd-sortable.js", "table-drag-rows.js"]) {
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
const event = (sourceId, targetId, canceled = false) => ({
    type: "dragEnd",
    canceled,
    source: { id: sourceId },
    target: targetId == null ? null : { id: targetId },
});

for (const [items, field, reorder] of [
    [rows, "name", window.dash_clientside.docs.reorderTableRows],
    [handleRows, "sort", window.dash_clientside.docs.reorderTableRows],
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
    const optimisticEvent = event("a", "c");
    optimisticEvent.source.index = field === "title" ? 0 : 2;
    assert.deepEqual(Array.from(reorder(optimisticEvent, items), (item) => item.key), ["b", "c", "a"]);
    assert.deepEqual(Array.from(reorder(event("a", "b"), result), item => item.key), ["a", "b", "c"]);
}

const children = rows.map(row => row.name);
const reorder = window.dash_clientside.docs.reorderSortableChildren;
const [next, code, firstOrder] = reorder({...event("a", "a"), source: {id: "a", index: 2}}, children);
assert.deepEqual(Array.from(next, item => item.props.sortableId), ["b", "c", "a"]);
assert.deepEqual(Array.from(next, item => item.props.index), [0, 1, 2]);
assert.equal(JSON.parse(code).type, "dragEnd");
assert.equal(firstOrder.revision, 1);
const [second, , secondOrder] = reorder({...event("a", "a"), source: {id: "a", index: 0}}, next, firstOrder);
assert.deepEqual(Array.from(second, item => item.props.sortableId), ["a", "b", "c"]);
assert.equal(secondOrder.revision, 2);
assert.deepEqual(Array.from(secondOrder.ids), ["a", "b", "c"]);
assert.equal(reorder(event("a", "b", true), second, secondOrder)[2], noUpdate);

console.log("Table clientside sorting tests passed");
