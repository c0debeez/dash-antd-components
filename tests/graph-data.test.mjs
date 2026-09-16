import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import test from 'node:test';
import ts from 'typescript';

const source = readFileSync(new URL('../src/utils/graph.ts', import.meta.url), 'utf8');
const { outputText } = ts.transpileModule(source, { compilerOptions: { module: ts.ModuleKind.ESNext } });
const { serializeGraphData } = await import(`data:text/javascript;base64,${Buffer.from(outputText).toString('base64')}`);

test('native graph serialization retains endpoints, hierarchy, and repeated application data', () => {
  const shared = { children: [{ target: 'business target', parent: 'business parent' }] };
  const data = {
    cells: [
      { id: 'child', parent: 'group', children: ['grandchild'], data: shared },
      { id: 'edge', source: { cell: 'child', port: 'out' }, target: { cell: 'next', port: 'in' }, data: shared },
    ],
  };
  const result = serializeGraphData(data);
  assert.deepEqual(result, data);
  result.cells[0].data.children[0].target = 'changed';
  assert.equal(data.cells[0].data.children[0].target, 'business target');
  assert.equal(result.cells[1].data.children[0].target, 'business target');
});
