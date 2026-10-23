const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { Script } = require('node:vm');

test('generated wildcard prop keys are quoted without changing string contents', async () => {
    const { normalizePropTypes } = await import('../../scripts/normalize-proptypes.mjs');
    const source = `var props = {data-*: pt.string, nested: pt.shape({aria-*: pt.string}),
        sample: pt.oneOf(['{data-*: literal', ', aria-*: literal'])}; // data-*: comment`;
    const normalized = normalizePropTypes(source, ['data-*', 'aria-*', 'nested', 'sample']);
    assert.ok(normalized.includes('"data-*": pt.string'));
    assert.ok(normalized.includes('"aria-*": pt.string'));
    assert.ok(normalized.includes("'{data-*: literal'"));
    assert.ok(normalized.includes("', aria-*: literal'"));
    assert.ok(normalized.endsWith('// data-*: comment'));
    assert.equal(normalizePropTypes(normalized, ['data-*', 'aria-*']), normalized);
    assert.throws(() => normalizePropTypes('var props = {broken-*: 1}', []), SyntaxError);
});

test('published development prop types are valid JavaScript', () => {
    const source = fs.readFileSync('dash_antd_components/proptypes.js', 'utf8');
    assert.doesNotThrow(() => new Script(source));
    assert.ok(source.includes('"data-*":'));
    assert.ok(source.includes('"aria-*":'));
});
