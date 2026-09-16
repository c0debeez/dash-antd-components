import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import vm from 'node:vm';
import ts from 'typescript';

const source = readFileSync(new URL('../src/utils/tianditu.ts', import.meta.url), 'utf8');
const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.CommonJS } });

function setup() {
  const scripts = [];
  const timeouts = new Map();
  const intervals = new Map();
  let nextId = 0;
  const context = vm.createContext({
    exports: {}, window: {}, URL, URLSearchParams,
    document: {
      createElement: () => ({ remove() { this.removed = true; } }),
      head: { appendChild: script => scripts.push(script) },
    },
    setTimeout: fn => { timeouts.set(++nextId, fn); return nextId; },
    clearTimeout: id => timeouts.delete(id),
    setInterval: fn => { intervals.set(++nextId, fn); return nextId; },
    clearInterval: id => intervals.delete(id),
  });
  vm.runInContext(outputText, context);
  return { load: context.exports.loadTianditu, context, scripts, timeouts, intervals };
}

test('preloaded SDK is reused without a key or another script', async () => {
  const env = setup();
  env.context.window.T = { Map() {}, LngLat() {} };
  await env.load();
  assert.equal(env.scripts.length, 0);
});

test('missing key rejects instead of using upstream demo credentials', async () => {
  const env = setup();
  await assert.rejects(env.load(' '), { name: 'TiandituLoadError' });
  assert.equal(env.scripts.length, 0);
});

test('concurrent maps share a load and encode the key', async () => {
  const env = setup();
  const first = env.load('test&key');
  const second = env.load('test&key');
  assert.equal(first, second);
  assert.equal(env.scripts.length, 1);
  assert.equal(new URL(env.scripts[0].src).searchParams.get('tk'), 'test&key');
  env.context.window.T = { Map() {}, LngLat() {} };
  env.scripts[0].onload();
  await first;
  assert.equal(env.timeouts.size, 0);
});

test('download failures reject, redact credentials and permit retries', async () => {
  const env = setup();
  const first = env.load('secret-key');
  const rejected = assert.rejects(first, error => error.name === 'TiandituLoadError' && !error.message.includes('secret-key'));
  env.scripts[0].onerror();
  await rejected;
  assert.equal(env.scripts[0].removed, true);
  const retry = env.load('corrected-key');
  assert.equal(env.scripts.length, 2);
  env.context.window.T = { Map() {}, LngLat() {} };
  env.scripts[1].onload();
  await retry;
});

test('loaded bootstrap waits until native constructors are available', async () => {
  const env = setup();
  const result = env.load('key');
  env.context.window.T = {};
  env.scripts[0].onload();
  assert.equal(env.intervals.size, 1);
  env.context.window.T = { Map() {}, LngLat() {} };
  for (const tick of env.intervals.values()) tick();
  await result;
  assert.equal(env.intervals.size, 0);
  assert.equal(env.timeouts.size, 0);
});

for (const downloaded of [false, true]) {
  test(`timeout cleans up ${downloaded ? 'SDK without T' : 'stalled download'}`, async () => {
    const env = setup();
    const result = env.load('key');
    const rejected = assert.rejects(result, { name: 'TiandituLoadError' });
    if (downloaded) env.scripts[0].onload();
    for (const timeout of env.timeouts.values()) timeout();
    await rejected;
    assert.equal(env.scripts[0].removed, true);
    assert.equal(env.intervals.size, 0);
    assert.equal(env.timeouts.size, 0);
  });
}
