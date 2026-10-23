"""Contracts for modal-to-main-form coordination."""

import json
from types import SimpleNamespace

import pytest
from dash import Dash, no_update
from dash.exceptions import PreventUpdate
from src.callbacks.data_entry import form_provider
from src.layouts.data_entry.form.layout import DEMOS


def callbacks():
    app = Dash(__name__, suppress_callback_exceptions=True)
    form_provider.register_provider_callbacks(app)
    return {entry["callback"].__wrapped__.__name__: entry["callback"].__wrapped__ for entry in app.callback_map.values()}


def test_provider_add_cancel_and_repeated_submissions(monkeypatch):
    callback = callbacks()["coordinate_users"]
    monkeypatch.setattr(form_provider, "ctx", SimpleNamespace(triggered_id="form-provider-add"))
    opened = callback(1, None, None, None, [])
    assert opened[0] is True
    assert all(field["value"] is None and field["errors"] == [] for field in opened[1])
    assert opened[2:] == (no_update, no_update, no_update)

    monkeypatch.setattr(form_provider, "ctx", SimpleNamespace(triggered_id="form-provider-user"))
    user = {"name": "Alice", "age": 0}
    first = callback(1, None, 1, user, [])
    assert first[0] is False
    assert first[2] == [{"name": ["users"], "value": [user]}]
    assert first[3] == [user]
    second = callback(2, None, 2, user, first[3])
    assert second[3] == [user, user]
    assert first[3] == [user]

    monkeypatch.setattr(form_provider, "ctx", SimpleNamespace(triggered_id="form-provider-modal"))
    canceled = callback(3, 1, 2, {"name": "Unsubmitted"}, second[3])
    assert canceled[0] is False
    assert canceled[2:] == (no_update, no_update, no_update)


def test_provider_ignores_invalid_or_initial_submissions(monkeypatch):
    monkeypatch.setattr(form_provider, "ctx", SimpleNamespace(triggered_id="form-provider-user"))
    callback = callbacks()["coordinate_users"]
    for count, values in [(None, None), (0, None), (1, {}), (1, {"name": "Alice"})]:
        with pytest.raises(PreventUpdate):
            callback(None, None, count, values, [])


def test_main_form_submission_contains_users():
    values = {"group": "Team", "users": [{"name": "Alice", "age": 20}]}
    assert json.loads(callbacks()["submit_group"](1, values)) == values


@pytest.mark.parametrize("locale", ["zh-cn", "en-us"])
def test_provider_demo_wires_modal_submit_and_executable_code(locale):
    demo = next(item for item in DEMOS if item.id == "form-provider")
    outer = demo.layout_for(locale).to_plotly_json()["props"]["children"]
    main, modal = outer[0].to_plotly_json()["props"]["children"]
    main_props = main.to_plotly_json()["props"]
    modal_props = modal.to_plotly_json()["props"]
    assert main_props["name"] == "basicForm"
    assert main_props["initialValues"] == {"users": []}
    assert modal_props["okButtonProps"] == {"htmlType": "submit", "form": "form-provider-user"}
    user = modal_props["children"].to_plotly_json()["props"]
    assert user["id"] == "form-provider-user"
    assert user["name"] == "userForm"
    assert modal_props["forceRender"] is True
    if locale == "en-us":
        assert main_props["children"][0].to_plotly_json()["props"]["label"] == "Group Name"
        assert user["children"][1].to_plotly_json()["props"]["label"] == "User Age"
    app = Dash(__name__, suppress_callback_exceptions=True)
    exec(compile(demo.python_source_for(locale), "<provider-demo>", "exec"), {"app": app})  # noqa: S102
    assert len(app.callback_map) == 2
