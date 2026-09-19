import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
import test from 'node:test';

const require = createRequire(import.meta.url);
const { StackY } = require('@antv/g2/lib/transform/stackY');
const { NormalizeY } = require('@antv/g2/lib/transform/normalizeY');
const { extractTooltip } = require('@antv/g2/lib/runtime/transform');
const examples = JSON.parse(readFileSync(new URL('../docs/src/resources/chart/references.json', import.meta.url))).examples;

function columns(options, data) {
  return Object.fromEntries(Object.entries(options.encode).map(([channel, field]) => [
    channel, { type: 'column', field, value: data.map(row => row[field] ?? field) },
  ]));
}

test('normalized area keeps geometry within 0..1 and tooltip shows each original share', () => {
  const options = examples.find(e => e.id === 'dac-reference-normalized-area').options;
  const indices = options.data.map((_, i) => i);
  let mark = { ...options, encode: columns(options, options.data) };
  [, mark] = StackY()(indices, mark);
  [, mark] = NormalizeY()(indices, mark);
  for (const channel of ['y', 'y1', 'y0']) {
    assert.ok(mark.encode[channel].value.every(value => value >= 0 && value <= 1));
  }
  const [, result] = extractTooltip(indices, mark, {});
  assert.deepEqual(result.tooltip.items[0].map(item => item.value), options.data.map(row => `${row.share}%`));
  assert.deepEqual(result.tooltip.title.map(item => item.value), options.data.map(row => row.quarter));
});

test('grouped revenue and target tooltip bind raw fields rather than invented channels', () => {
  const options = examples.find(e => e.id === 'dac-reference-channel-target').options;
  for (const child of options.children.filter(mark => mark.tooltip !== false)) {
    const data = child.data ?? options.data;
    const indices = data.map((_, i) => i);
    const [, result] = extractTooltip(indices, { ...child, data, encode: columns(child, data) }, {});
    const field = child.tooltip.items[0].field;
    assert.deepEqual(result.tooltip.items[0].map(item => item.value), data.map(row => row[field].toFixed(1)));
    assert.ok(data.every(row => options.scale.color.domain.includes(row.channel)));
  }
});
