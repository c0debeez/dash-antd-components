const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const { Script } = require('node:vm');
const vm = require('node:vm');
const PropTypes = require('prop-types');

function generatedValidators() {
    const metadata = JSON.parse(fs.readFileSync('dash_antd_components/metadata.json', 'utf8'));
    const components = Object.fromEntries(Object.values(metadata).map(({ displayName }) => [displayName, {}]));
    vm.runInNewContext(fs.readFileSync('dash_antd_components/proptypes.js', 'utf8'), {
        window: { PropTypes, dash_antd_components: components },
    });
    return components;
}

const descriptor = (type = 'Icon', props = { icon: 'close-outlined' }) => ({ namespace: 'dash_antd_components', type, props });
const secret = require('prop-types/lib/ReactPropTypesSecret');

function check(components, name, prop, value) {
    return components[name].propTypes[prop]({ [prop]: value }, prop, name, 'prop', prop, secret);
}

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

test('floating button tooltip validators accept object configurations', () => {
    const components = generatedValidators();
    for (const name of ['FloatButton', 'FloatButtonGroup', 'BackTop']) {
        for (const tooltip of ['Documents', 1, false, { title: 'Documents', placement: 'left', color: '#1677ff' }]) {
            assert.equal(check(components, name, 'tooltip', tooltip), null, name);
        }
    }
});

test('reported JSON configurations pass the actual generated browser validators', () => {
    const components = generatedValidators();
    const cases = [
        ['Text', 'ellipsis', { tooltip: { title: 'I am ellipsis now!', placement: 'top' } }],
        ['Breadcrumb', 'items', [{ title: 'Home' }, { title: 'Other', menu: { items: [{ key: 'one', label: descriptor('Text', { children: 'Link' }) }] } }]],
        ['Dropdown', 'menu', { items: [{ key: 'one', icon: descriptor(), label: 'One' }] }],
        ['SearchInput', 'enterButton', true],
        ['Tree', 'checkable', true],
        ['Slider', 'disabled', [false, false, false]],
        ['Drawer', 'closable', { placement: 'end', closeIcon: descriptor() }],
        ['Drawer', 'closable', { 'aria-label': 'Close drawer' }],
        ['Drawer', 'mask', { enabled: true, blur: true }],
        ['Progress', 'size', [300, 20]],
        ['Progress', 'strokeColor', { '0%': '#108ee9', '100%': '#87d068' }],
        ['BorderBeam', 'color', [{ color: '#1677ff', percent: 0 }, { color: '#95de64', percent: 100 }]],
        ['Chart', 'export', { format: 'png' }],
        ['Infographic', 'export', { format: 'png', filename: 'openai-infographic' }],
        ['AudioPlayer', 'events', { play: true, pause: true, ended: true, trackchange: true, timeupdate: { throttle: 1000 } }],
        ['AudioPlayer', 'eventData', { schemaVersion: 1, source: 'audio', name: 'play', category: 'lifecycle', sequence: 1, timestamp: 1 }],
        ['CheckableTagGroup', 'value', ['text', 'annotations', 'forms']],
        ['Collapse', 'items', [{ key: 'output', label: 'Output', forceRender: true, children: descriptor('Highlight', { id: 'tooltip-state-output', code: '' }) }]],
    ];
    for (const [name, prop, value] of cases) {
        assert.equal(check(components, name, prop, value), null, `${name}.${prop}`);
    }
});

test('recovered schemas continue rejecting invalid values', () => {
    const components = generatedValidators();
    const cases = [
        ['Slider', 'disabled', [false, 'wrong']],
        ['Drawer', 'mask', { enabled: 'wrong' }],
        ['BorderBeam', 'color', [{ color: '#fff', percent: 'wrong' }]],
        ['Chart', 'export', { format: 'wrong' }],
        ['AudioPlayer', 'events', { timeupdate: { throttle: 'wrong' } }],
        ['AudioPlayer', 'eventData', { schemaVersion: 2 }],
        ['CheckableTagGroup', 'value', [{}]],
        ['SearchInput', 'enterButton', { arbitrary: 'not a node' }],
        ['Flex', 'justify', {}],
    ];
    for (const [name, prop, value] of cases) assert.ok(check(components, name, prop, value), `${name}.${prop}`);
});

test('Ant Design 6.7 props accept JSON and Dash slots without widening scalar contracts', () => {
    const components = generatedValidators();
    const cases = [
        ['BorderBeam', 'items', [{color: [{color: '#1677ff', percent: 0}], lineWidth: 2, size: 60}, {color: '#52c41a'}]],
        ['Text', 'shimmer', {duration: [1, 2]}],
        ['Paragraph', 'shimmer', true],
        ['Title', 'shimmer', {duration: 2}],
        ['Link', 'shimmer', true],
        ['Space', 'align', 'stretch'],
        ['Form', 'labelAlign', 'start'],
        ['FormItem', 'labelAlign', 'end'],
        ['Slider', 'ariaDescribedByForHandle', ['start-help', 'end-help']],
        ['Listy', 'scrollWidth', 600],
        ['Listy', 'rowHoverable', false],
        ['Tabs', 'more', {open: true, icon: descriptor()}],
        ['Table', 'expandable', {showExpandAll: true, columnTitle: {function: 'test.title'}}],
        ['Cascader', 'checkStrictly', true],
        ['CascaderPanel', 'checkStrictly', true],
        ['Select', 'autoComplete', 'off'],
        ['CheckboxGroup', 'classNames', {root: 'group', itemLabel: 'label'}],
        ['RadioGroup', 'styles', {itemLabel: {color: 'red'}}],
    ];
    for (const name of ['DatePicker', 'DateRangePicker', 'TimePicker', 'TimeRangePicker', 'Select', 'AutoComplete', 'Cascader', 'TreeSelect']) {
        cases.push([name, 'suffix', descriptor()]);
        cases.push([name, 'allowClear', {clearIcon: descriptor(), disabled: false, tabIndex: -1}]);
    }
    for (const name of ['Input', 'InputNumber', 'TextAreaInput', 'SearchInput', 'PasswordInput', 'Mentions']) {
        cases.push([name, 'allowClear', {clearIcon: descriptor(), disabled: false, tabIndex: -1, label: 'Clear'}]);
    }
    for (const name of ['Select', 'AutoComplete', 'Cascader', 'TreeSelect']) {
        cases.push([name, 'suffix', {function: 'test.suffix'}]);
    }
    for (const [name, prop, value] of cases) assert.equal(check(components, name, prop, value), null, `${name}.${prop}`);
    for (const [name, prop, value] of [
        ['BorderBeam', 'items', [{color: [{color: '#fff', percent: 'wrong'}]}]],
        ['Text', 'shimmer', {duration: 'wrong'}],
        ['InputNumber', 'allowClear', {tabIndex: 'wrong'}],
        ['Cascader', 'checkStrictly', 'wrong'],
        ['Tabs', 'more', {open: 'wrong'}],
    ]) assert.ok(check(components, name, prop, value), `${name}.${prop}`);
});

test('serialized slot validator normalization is idempotent', async () => {
    const { normalizePropTypes } = await import('../../scripts/normalize-proptypes.mjs');
    const source = fs.readFileSync('dash_antd_components/proptypes.js', 'utf8');
    assert.equal(normalizePropTypes(source, ['data-*', 'aria-*']), source);
});
