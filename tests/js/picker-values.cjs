const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const ts = require('typescript');
const dayjs = require('dayjs');
require('dayjs/locale/zh-cn');
require('dayjs/locale/fr');

function load(path) {
    const module = {exports: {}};
    const compiled = ts.transpileModule(fs.readFileSync(path, 'utf8'), {
        compilerOptions: {module: ts.ModuleKind.CommonJS, esModuleInterop: true},
    }).outputText;
    new Function('module', 'exports', 'require', compiled)(module, module.exports,
        id => id.startsWith('utils/') ? {} : require(id));
    return module.exports;
}
const dates = load('src/utils/datePicker.ts');
const times = load('src/components/fragments/TimePickerShared.ts');

for (const locale of ['en', 'zh-cn', 'fr']) {
    test(`${locale} time and date labels round trip through JSON`, () => {
        const date = dayjs('2026-10-23T14:21:31').locale(locale);
        const format = times.getTimePickerFormat(undefined, true);
        assert.equal(format, 'hh:mm:ss A');
        const serialized = times.serializeTimePickerValue(date, date.format(format), format);
        assert.equal(serialized, '02:21:31 PM');
        assert.equal(times.parseTimePickerValue(JSON.parse(JSON.stringify(serialized)), format).hour(), 14);
        const range = times.serializeTimePickerValue([date, date.add(1, 'hour')], ['', ''], format);
        assert.deepEqual(range, ['02:21:31 PM', '03:21:31 PM']);
        assert.equal(times.parseTimePickerValue(range[1], format).hour(), 15);
        const dateFormat = 'DD MMM YYYY h:mm:ss A';
        const dateText = dates.serializeDatePickerValue(date, date.format(dateFormat), dateFormat, true);
        assert.equal(dateText, '23 Oct 2026 2:21:31 PM');
        assert.equal(dates.parseDatePickerValue(dateText, 'date', dateFormat).format('YYYY-MM-DD HH:mm:ss'), '2026-10-23 14:21:31');
        assert.equal(date.locale(), locale);
    });
}

test('legacy 12-hour values remain readable and clears remain null', () => {
    for (const text of ['1:20:30 pm', '01:20:30 pm', '1:20:30 PM', '01:20:30 PM']) {
        assert.equal(times.parseTimePickerValue(text, 'hh:mm:ss A').hour(), 13);
    }
    assert.equal(times.serializeTimePickerValue(null, ['', ''], 'HH:mm:ss'), null);
    assert.equal(times.parseTimePickerValue(null, 'HH:mm:ss'), null);
});
