const assert = require("node:assert/strict");
const vm = require("node:vm");
const bundleSource = require("./bundle-source.cjs");

const noUpdate = {};
const window = { dash_clientside: { no_update: noUpdate } };
vm.runInNewContext(bundleSource("dnd-sort-order.js"), { window });
const source = bundleSource("listy-drag-sorting.js");
vm.runInNewContext(source, { window });
const reorder = window.dash_clientside.docs.reorderListyItems;
const items = [0, 1, 2, 3].map((id) => ({
    id,
    children: {
        type: "Sortable",
        namespace: "dash_antd_components",
        props: { children: `Item ${id}`, sortableId: id, index: id },
    },
}));
const event = (sourceId, targetId, canceled = false) => ({
    type: "dragEnd",
    canceled,
    source: { id: sourceId },
    target: { id: targetId },
});

const result = reorder(event(1, 3), items);
assert.deepEqual(Array.from(result, (item) => item.id), [0, 2, 3, 1]);
assert.deepEqual(Array.from(result, (item) => item.children.props.index), [0, 1, 2, 3]);
assert.deepEqual(Array.from(result, (item) => item.children.props.sortableId), [0, 2, 3, 1]);
assert.deepEqual(Array.from(items, (item) => item.id), [0, 1, 2, 3]);
assert.equal(items[1].children.props.index, 1);
assert.equal(reorder(event(1, 3, true), items), noUpdate);
assert.equal(reorder(event(1, 1), items), noUpdate);
assert.equal(reorder(event(1, 99), items), noUpdate);
assert.equal(reorder(null, items), noUpdate);
assert.equal(reorder({ type: "dragMove" }, items), noUpdate);
assert.deepEqual(Array.from(reorder({ ...event(1, 1), source: { id: 1, index: 3 } }, items), item => item.id), [0, 2, 3, 1]);
assert.equal(reorder({ ...event(1, 1), source: { id: 1, index: 9 } }, items), noUpdate);
assert.equal(reorder({ ...event(1, 1), target: null, source: { id: 1, index: 3 } }, items), noUpdate);
const second = reorder({ ...event(1, 1), source: { id: 1, index: 0 } }, result);
assert.deepEqual(Array.from(second, item => item.id), [1, 0, 2, 3]);
assert.deepEqual(Array.from(second, item => item.children.props.index), [0, 1, 2, 3]);

console.log("Listy clientside sorting tests passed");
