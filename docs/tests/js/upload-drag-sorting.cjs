const assert = require("node:assert/strict");
const vm = require("node:vm");
const bundleSource = require("./bundle-source.cjs");

const noUpdate = {};
const window = { dash_clientside: { no_update: noUpdate } };
vm.runInNewContext(bundleSource("dnd-sort-order.js"), { window });
vm.runInNewContext(bundleSource("upload-drag-sorting.js"), { window });

const reorder = window.dash_clientside.docs.reorderUploadFiles;
const files = ["-1", "-2", "-3"].map(uid => ({ uid, name: `File ${uid}` }));
const event = {
    type: "dragEnd",
    canceled: false,
    source: { id: "-1", index: 2 },
    target: { id: "-1" },
};

const reordered = reorder(event, files);
assert.deepEqual(Array.from(reordered, file => file.uid), ["-2", "-3", "-1"]);
assert.deepEqual(Array.from(files, file => file.uid), ["-1", "-2", "-3"]);
assert.equal(reorder({ ...event, canceled: true }, files), noUpdate);
assert.equal(reorder({ ...event, source: { id: "unknown", index: 2 } }, files), noUpdate);

console.log("Upload clientside sorting tests passed");
