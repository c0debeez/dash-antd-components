import assert from "node:assert/strict";
import test from "node:test";
import { extractBlocks, extractCalls } from "./fetch_g2_options.mjs";

test("preserves commented examples without treating them as executable setters", () => {
    const markdown = "```js\n// chart.options({type: 'point'});\n```";
    const [block] = extractBlocks(markdown);
    assert.equal(block.code, "// chart.options({type: 'point'});");
    assert.deepEqual(extractCalls(block).calls, []);
});

test("preserves functions, variables, multiple setters and ignores getters", () => {
    const code =
        "const data = []; chart.options({data, labels: [{text: d => `${d.name}%`}]}); chart['options'](spec); chart.options();";
    const { calls, diagnostics } = extractCalls({ code, line: 10 });
    assert.equal(calls.length, 2);
    assert.equal(calls[0].optionsCode, "{data, labels: [{text: d => `${d.name}%`}]}");
    assert.equal(calls[1].optionsCode, "spec");
    assert.equal(calls[0].line, 10);
    assert.deepEqual(diagnostics, []);
});

test("keeps malformed and negative examples with diagnostics and section context", () => {
    const markdown =
        "# Demo\n## Wrong\n```javascript\nchart.options({data: [...]});\n```\n## Good\n~~~ts\nchart.options({type: 'point'});\n~~~";
    const blocks = extractBlocks(markdown);
    assert.equal(blocks.length, 2);
    assert.equal(blocks[0].section, "Demo / Wrong");
    assert.equal(blocks[0].line, 4);
    assert.ok(extractCalls(blocks[0]).diagnostics.length);
    assert.equal(extractCalls(blocks[0]).calls.length, 1);
    assert.equal(extractCalls(blocks[1]).calls[0].optionsCode, "{type: 'point'}");
});
