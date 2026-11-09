import json
import shutil
import subprocess
from pathlib import Path
from threading import Thread

import pytest
from dash import Dash, dcc
from src.callbacks.data_entry.form import register_callbacks
from src.layouts.data_entry.form.layout import FORM_JS, callback_validation, dependencies, dynamic_list
from src.utils.i18n import localize_component
from werkzeug.serving import make_server

import dash_antd_components as dac

FORM_PROBE = r"""
const errors = [];
const originalError = console.error;
console.error = (...args) => {
    errors.push(args.map(String).join(' '));
    originalError(...args);
};
window.addEventListener('error', event => errors.push(event.message));
window.addEventListener('unhandledrejection', event => errors.push(String(event.reason)));
const delay = () => new Promise(resolve => setTimeout(resolve, 50));
const ruleFactory = window.dashAntdFunctions.form.confirmPasswordRule;
const validationCalls = [];
window.dashAntdFunctions.form.confirmPasswordRule = (form, options) => {
    window.formUnderTest = form;
    const rule = ruleFactory(form, options);
    return {...rule, validator: (...args) => {
        validationCalls.push([args[1], form.getFieldValue('password')]);
        return rule.validator(...args);
    }};
};
async function until(predicate, description) {
    for (let attempt = 0; attempt < 100; attempt++) {
        if (predicate()) return;
        await delay();
    }
    throw new Error(description);
}
function fill(input, value) {
    if (!input.isConnected) throw new Error('Input was detached');
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, value);
    input.dispatchEvent(new Event('input', {bubbles: true}));
    input.dispatchEvent(new Event('change', {bubbles: true}));
}
async function checkForms() {
    const checks = [];
    try {
        await until(() => document.querySelectorAll('#form-dependencies input').length === 2, 'Inputs did not render');
        const [password, confirmation] = document.querySelectorAll('#form-dependencies input');
        const snapshot = () => document.querySelector('#form-dependencies-values').textContent.trim();
        const confirmationItem = confirmation.closest('.ant-form-item');
        const mismatch = () => confirmationItem.textContent.includes(messages.mismatch);
        fill(confirmation, 'first');
        await until(mismatch, 'Confirmation did not reject a mismatch');
        await until(() => snapshot().includes('"password2": "first"'), 'Confirmation did not publish snapshot');
        const initialSnapshot = snapshot();
        fill(password, 'first');
        await until(() => !mismatch() && !window.formUnderTest.isFieldValidating('password2') &&
            window.formUnderTest.getFieldError('password2').length === 0,
            'Password change did not clear confirmation error');
        if (snapshot() !== initialSnapshot) throw new Error('Password changed the selective snapshot');
        fill(password, 'second');
        await until(mismatch, 'Password change did not revalidate confirmation');
        if (snapshot() !== initialSnapshot) throw new Error('Password changed the selective snapshot');
        fill(confirmation, 'second');
        await until(() => !mismatch(), 'Matching confirmation remained invalid');
        await until(() => {
            try {
                const values = JSON.parse(snapshot());
                return values.password === 'second' && values.password2 === 'second';
            } catch {
                return false;
            }
        }, 'Snapshot did not capture current field values');
        checks.push('dependencies', 'selective-snapshot');

        const username = document.querySelector('#form-callback-validation-username');
        const loginPassword = document.querySelector('#form-callback-validation-password');
        const usernameItem = username.closest('.ant-form-item');
        const passwordItem = loginPassword.closest('.ant-form-item');
        const help = item => item.querySelector('.ant-form-item-explain')?.textContent.trim() || '';
        const submit = document.querySelector('#form-callback-validation-submit');
        const cases = [
            ['', '', messages.usernameRequired, messages.passwordRequired, 'error', 'error'],
            ['', '123456', messages.usernameRequired, '', 'error', ''],
            ['fac', '', '', messages.passwordRequired, '', 'error'],
            ['missing', '123456', messages.unknown, '', 'error', ''],
            ['fac', 'wrong', '', messages.wrong, '', 'error'],
            ['fac', '123456', '', messages.correct, '', 'success'],
            ['', '', messages.usernameRequired, messages.passwordRequired, 'error', 'error']
        ];
        for (const [user, secret, userHelp, passwordHelp, userStatus, passwordStatus] of cases) {
            fill(username, user);
            fill(loginPassword, secret);
            await delay();
            submit.click();
            await until(() => help(usernameItem) === userHelp && help(passwordItem) === passwordHelp,
                `Unexpected login feedback for ${user}/${secret}`);
            for (const [item, status] of [[usernameItem, userStatus], [passwordItem, passwordStatus]]) {
                if (status && !item.classList.contains(`ant-form-item-has-${status}`)) {
                    throw new Error(`Missing ${status} validation status`);
                }
                if (!status && (item.classList.contains('ant-form-item-has-error') ||
                    item.classList.contains('ant-form-item-has-success'))) {
                    throw new Error('Stale validation status');
                }
            }
            checks.push(`login:${user}/${secret}`);
        }
    } catch (error) {
        errors.push(String(error));
        errors.push(JSON.stringify({
            values: window.formUnderTest?.getFieldsValue(),
            validationCalls,
            validation: window.formUnderTest?.getFieldError('password2'),
            inputs: Array.from(document.querySelectorAll('#form-dependencies input')).map(input => input.value)
        }));
    }
    const result = document.createElement('pre');
    result.id = 'form-probe-result';
    result.textContent = JSON.stringify({checks, errors});
    document.body.appendChild(result);
}
setTimeout(checkForms, 50);
"""


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_form_validation_and_selective_snapshot_in_chrome(locale, tmp_path):
    messages = {
        key: localize_component(message, locale)
        for key, message in {
            "mismatch": "两次输入的密码不一致！",
            "usernameRequired": "用户名不能为空！",
            "passwordRequired": "密码不能为空！",
            "unknown": "用户不存在！",
            "wrong": "密码错误！",
            "correct": "密码正确！",
        }.items()
    }
    report = run_form_probe(locale, [dependencies(), callback_validation()], FORM_PROBE, messages, tmp_path)
    assert report["errors"] == [], report
    assert len(report["checks"]) == 9


def run_form_probe(
    locale,
    examples,
    probe,
    messages,
    tmp_path,
    *,
    register=register_callbacks,
    javascript=FORM_JS,
    assets_folder=None,
):
    chrome = shutil.which("google-chrome") or shutil.which("chromium")
    node = shutil.which("node")
    if not chrome or not node:
        pytest.skip("Chromium and Node.js are required for Form interaction checks")
    app = Dash(
        __name__,
        suppress_callback_exceptions=True,
        assets_folder=str(assets_folder) if assets_folder is not None else "assets",
    )
    app.layout = dac.ConfigProvider(
        [
            dcc.Store(id="locale", data=locale),
            *[localize_component(example, locale) for example in examples],
        ]
    )
    register(app)
    app.index_string = app.index_string.replace(
        "{%scripts%}",
        "{%scripts%}<script>" + javascript + "\nconst messages = " + json.dumps(messages) + ";\n" + probe + "</script>",
    )
    with make_server("127.0.0.1", 0, app.server, threaded=True) as server:
        thread = Thread(target=server.serve_forever, daemon=True)
        thread.start()
        try:
            result = subprocess.run(  # noqa: S603 - local browser probe, temporary profile.
                [
                    node,
                    str(Path(__file__).parent / "browser_probe.cjs"),
                    chrome,
                    f"http://127.0.0.1:{server.server_port}",
                    str(tmp_path / "chrome-profile"),
                    "form-probe-result",
                ],
                capture_output=True,
                text=True,
                timeout=60,
                check=False,
            )
            assert result.returncode == 0, result.stderr
            report = json.loads(result.stdout)
        finally:
            server.shutdown()
            thread.join(timeout=5)
    return report


DYNAMIC_LIST_PROBE = r"""
const errors = [];
const originalError = console.error;
console.error = (...args) => {
    errors.push(args.map(String).join(' '));
    originalError(...args);
};
window.addEventListener('error', event => errors.push(event.message));
window.addEventListener('unhandledrejection', event => errors.push(String(event.reason)));
const delay = () => new Promise(resolve => setTimeout(resolve, 50));
async function until(predicate, description) {
    for (let attempt = 0; attempt < 100; attempt++) {
        if (predicate()) return;
        await delay();
    }
    throw new Error(description);
}
function fill(input, value) {
    Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set.call(input, value);
    input.dispatchEvent(new Event('input', {bubbles: true}));
    input.dispatchEvent(new Event('change', {bubbles: true}));
}
async function checkList() {
    const checks = [];
    window.pythonProbeState = {checks, errors};
    try {
        await until(() => document.querySelector('#form-passenger-add') &&
            document.querySelector('#form-passenger-output') &&
            document.querySelector('#form-passenger-form button[type="submit"]'),
            'List actions and output did not render');
        const form = document.querySelector('#form-passenger-form');
        const inputs = () => Array.from(form.querySelectorAll('input'));
        const values = () => inputs().map(input => input.value);
        const removes = () => Array.from(form.querySelectorAll('.form-passenger-remove'));
        const output = () => document.querySelector('#form-passenger-output').textContent.trim();
        const listError = () => Array.from(form.querySelectorAll('.ant-form-item-explain-error'))
            .some(node => node.textContent === messages.minimum);
        const submit = form.querySelector('button[type="submit"]');
        const initialOutput = output();
        if (inputs().length || submit.disabled) throw new Error('Initial list must be empty and submittable');
        submit.click();
        await until(listError, 'FormErrorList did not display minimum passenger count');
        if (output() !== initialOutput) throw new Error('Invalid list submitted successfully');
        checks.push('list-error');

        document.querySelector('#form-passenger-add').click();
        await until(() => inputs().length === 1, 'Appending did not create a field');
        if (removes().length) throw new Error('The only field should not have a remove action');
        fill(inputs()[0], '   ');
        submit.click();
        await until(() => form.textContent.includes(messages.required), 'Whitespace did not fail field validation');
        if (output() !== initialOutput) throw new Error('Whitespace submitted successfully');
        fill(inputs()[0], 'Alice');
        document.querySelector('#form-passenger-add-head').click();
        await until(() => inputs().length === 2, 'Head insertion failed');
        if (JSON.stringify(values()) !== JSON.stringify([messages.headValue, 'Alice'])) {
            throw new Error('Head insertion lost the existing value');
        }
        await until(() => !listError(), 'Valid list retained its minimum-count error');
        await until(() => removes().length === 2, 'Removal icons did not render');
        const labels = form.querySelectorAll('.ant-form-item-label');
        if (labels.length !== 1 || !labels[0].textContent.includes(messages.label)) {
            throw new Error('Only the first passenger should display the label');
        }
        checks.push('required-field', 'head-insertion');

        fill(inputs()[0], 'Head');
        await delay();
        document.querySelector('#form-passenger-add').click();
        await until(() => inputs().length === 3, 'Appending a third field failed');
        fill(inputs()[2], 'Tail');
        async function submitNames(expected) {
            await delay();
            submit.click();
            await until(() => {
                try { return JSON.stringify(JSON.parse(output()).names) === JSON.stringify(expected); }
                catch { return false; }
            }, 'Submitted names did not match the visible list');
        }
        await submitNames(['Head', 'Alice', 'Tail']);
        removes()[1].click();
        await until(() => inputs().length === 2, 'Removing the middle field failed');
        if (JSON.stringify(values()) !== JSON.stringify(['Head', 'Tail'])) {
            throw new Error('Removal did not preserve the remaining values');
        }
        await submitNames(['Head', 'Tail']);
        checks.push('append', 'remove', 'submit');

        removes()[0].click();
        await until(() => inputs().length === 1, 'Removing to a single passenger failed');
        await until(listError, 'List error did not return after removal');
        if (removes().length || values()[0] !== 'Tail') throw new Error('Single remaining field is incorrect');
        const previousOutput = output();
        submit.click();
        await delay();
        if (output() !== previousOutput) throw new Error('Single-passenger list submitted successfully');
        document.querySelector('#form-passenger-add-head').click();
        await until(() => inputs().length === 2 && !listError(), 'Restoring two passengers did not clear the error');
        await submitNames([messages.headValue, 'Tail']);
        checks.push('remove-to-one', 'error-recovery');
    } catch (error) {
        errors.push(String(error));
        errors.push(document.querySelector('#form-passenger-form')?.textContent);
        errors.push(document.querySelector('#form-passenger-output')?.textContent);
        errors.push(Array.from(document.querySelectorAll('#form-passenger-form input')).map(input => input.value));
        errors.push(Array.from(document.querySelectorAll('[class*="explain"]')).map(node => node.className));
    }
    const result = document.createElement('pre');
    result.id = 'form-probe-result';
    result.textContent = JSON.stringify({checks, errors});
    document.body.appendChild(result);
}
setTimeout(checkList, 50);
"""


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_python_dynamic_form_list_validation_and_operations_in_chrome(locale, tmp_path):
    messages = {
        key: localize_component(value, locale)
        for key, value in {
            "minimum": "至少需要两位乘客",
            "required": "请填写乘客姓名或删除此项。",
            "headValue": "首位乘客",
            "label": "乘客",
        }.items()
    }
    report = run_form_probe(locale, [dynamic_list()], DYNAMIC_LIST_PROBE, messages, tmp_path)
    assert report["errors"] == [], report
    assert len(report["checks"]) == 8
