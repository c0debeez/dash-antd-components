const assert = require("node:assert/strict");
const vm = require("node:vm");
const bundleSource = require("./bundle-source.cjs");

const noUpdate = {};
const window = { dash_clientside: { no_update: noUpdate } };
vm.runInNewContext(bundleSource("dnd-sort-order.js"), { window });
vm.runInNewContext(bundleSource("tabs-drag-sorting.js"), { window });

const reorder = window.dash_clientside.docs.reorderTabs;
const original = ["1", "2", "3"].map(key => ({ key, label: `Tab ${key}` }));
const event = (id, index) => ({
    type: "dragEnd",
    canceled: false,
    source: { id: `tabs-draggable-${id}`, index, data: { key: id } },
    target: { id: `tabs-draggable-${id}` },
});

const [firstItems, firstBar] = reorder(event("1", 2), original);
assert.deepEqual(Array.from(firstItems, item => item.key), ["2", "3", "1"]);
assert.deepEqual(Array.from(firstBar.options.keys), ["2", "3", "1"]);
assert.equal(firstBar.function, "tabs.draggableTabBar");
assert.deepEqual(Array.from(original, item => item.key), ["1", "2", "3"]);

const [secondItems, secondBar] = reorder(event("1", 0), firstItems);
assert.deepEqual(Array.from(secondItems, item => item.key), ["1", "2", "3"]);
assert.deepEqual(Array.from(secondBar.options.keys), ["1", "2", "3"]);

const [ignoredItems, ignoredBar] = reorder({ ...event("1", 2), canceled: true }, original);
assert.equal(ignoredItems, noUpdate);
assert.equal(ignoredBar, noUpdate);

console.log("Tabs clientside sorting tests passed");
