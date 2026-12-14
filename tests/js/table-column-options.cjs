const assert = require("node:assert/strict");
const test = require("node:test");
const { isTableColumnHidden, resolveLocalSorter } = require("../../src/components/fragments/tableColumnOptions.ts");

test("natural string sorting and numeric sorting use nested column values", () => {
    const natural = resolveLocalSorter({ type: "string", numeric: true, multiple: 2 }, ["owner", 0, "name"]);
    assert.equal(natural.multiple, 2);
    assert.ok(natural.compare({ owner: [{ name: "Task 2" }] }, { owner: [{ name: "Task 10" }] }) < 0);
    const numeric = resolveLocalSorter({ type: "number" }, "cost");
    assert.ok(numeric.compare({ cost: "2" }, { cost: 10 }) < 0);
    assert.equal(numeric.compare({ cost: "" }, { cost: false }), 0);
});

test("invalid dates and null values stay at the configured end in either direction", () => {
    const valid = { date: "2026-01-10" };
    const invalid = { date: "not a date" };
    for (const [nulls, sign] of [
        ["first", -1],
        ["last", 1],
    ]) {
        const { compare } = resolveLocalSorter({ type: "date", nulls }, "date");
        assert.equal(Math.sign(compare(invalid, valid, "ascend")), sign);
        assert.equal(Math.sign(-compare(invalid, valid, "descend")), sign);
        assert.ok(compare(valid, { date: "2026-02-10" }) < 0);
        assert.equal(compare({}, invalid), 0);
    }
});

test("declarative sorting does not replace custom and remote sorters", () => {
    const compare = () => 1;
    const custom = { compare, multiple: 3 };
    assert.equal(resolveLocalSorter(true, "name"), true);
    assert.equal(resolveLocalSorter(compare, "name"), compare);
    assert.equal(resolveLocalSorter(custom, "name"), custom);
});

test("allowlist keeps original leaf keys, explicit hidden columns and special columns", () => {
    const nested = { dataIndex: ["project", "name"] };
    const zero = { key: 0, dataIndex: "zero" };
    const hidden = { key: "private", hidden: true };
    const group = { key: "group", children: [nested, zero, hidden] };
    const visible = new Set(["project.name", "private"]);
    assert.equal(isTableColumnHidden(group, visible), false);
    assert.equal(isTableColumnHidden(nested, visible), false);
    assert.equal(isTableColumnHidden(zero, visible), true);
    assert.equal(isTableColumnHidden(zero, new Set([0])), false);
    assert.equal(isTableColumnHidden(hidden, visible), true);
    assert.equal(isTableColumnHidden(group, new Set(["group"])), true);
    assert.equal(isTableColumnHidden({ type: "selection" }, new Set()), false);
    assert.equal(isTableColumnHidden({ type: "expand" }, new Set()), false);
    assert.deepEqual(group.children, [nested, zero, hidden]);
});
