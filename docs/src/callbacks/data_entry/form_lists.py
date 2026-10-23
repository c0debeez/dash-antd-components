"""Dash-native state and ordering for the Form.List documentation demos."""

from __future__ import annotations

import json

from dash import ALL, Input, Output, State, ctx, no_update
from dash.exceptions import PreventUpdate

from ...layouts.data_entry.form.lists import complex_item, sortable_row, user_row

SORTABLE_REORDER_JS = """function (event, children, previous) {
    const noUpdate = window.dash_clientside.no_update;
    if (!event || event.type !== 'dragEnd' || event.canceled || !Array.isArray(children)) {
        return [noUpdate, noUpdate, noUpdate];
    }
    const source = event.source;
    const target = event.target;
    if (!source || !target || source.id == null || target.id == null) {
        return [noUpdate, noUpdate, noUpdate];
    }
    const rows = new Map(children.map(item => [item.props.sortableId, item]));
    const ids = previous && Array.isArray(previous.ids) ? previous.ids : children.map(item => item.props.sortableId);
    const from = ids.indexOf(source.id);
    const targetIndex = ids.indexOf(target.id);
    const to = Number.isInteger(source.index) ? source.index : targetIndex;
    if (from < 0 || targetIndex < 0 || to < 0 || to >= children.length || from === to) {
        return [noUpdate, noUpdate, noUpdate];
    }
    const reordered = ids.slice();
    reordered.splice(to, 0, reordered.splice(from, 1)[0]);
    // dnd-kit has already moved the DOM. Updating children would remount the fields in Dash 4.
    reordered.forEach((id, index) => {
        const item = rows.get(id);
        if (item && item.props.index !== index) {
            window.dash_clientside.set_props(item.props.id, {index});
        }
    });
    return [
        noUpdate,
        JSON.stringify(event, null, 2),
        {revision: ((previous && previous.revision) || 0) + 1, ids: reordered}
    ];
}"""


def register_nested_callbacks(app):
    @app.callback(
        Output("form-users-state", "data"),
        Output("form-users-list", "children"),
        Input("form-users-add", "n_clicks"),
        Input({"type": "form-users-remove", "index": ALL}, "n_clicks"),
        State("form-users-state", "data"),
        State({"type": "form-users-first", "index": ALL}, "id"),
        State({"type": "form-users-first", "index": ALL}, "value"),
        State({"type": "form-users-last", "index": ALL}, "value"),
        prevent_initial_call=True,
    )
    def update_users(_add, _remove, state, first_ids, first_values, last_values):
        ids = list(state["ids"])
        values = {
            field_id["index"]: (first, last) for field_id, first, last in zip(first_ids, first_values, last_values, strict=True)
        }
        next_id = state["nextId"]
        if ctx.triggered_id == "form-users-add":
            ids.append(next_id)
            next_id += 1
        elif isinstance(ctx.triggered_id, dict):
            user_id = ctx.triggered_id["index"]
            if user_id not in ids:
                raise PreventUpdate
            ids.remove(user_id)
        else:
            raise PreventUpdate
        return {"ids": ids, "nextId": next_id}, [user_row(user_id, *values.get(user_id, ("", ""))) for user_id in ids]

    @app.callback(
        Output("form-users-errors", "errors"),
        Output("form-users-output", "code"),
        Input("form-users-form", "n_submit"),
        Input("form-users-state", "data"),
        State({"type": "form-users-first", "index": ALL}, "value"),
        State({"type": "form-users-last", "index": ALL}, "value"),
        State("locale", "data"),
        prevent_initial_call=True,
    )
    def validate_users(_submit, _state, first_values, last_values, locale):
        if ctx.triggered_id != "form-users-form":
            return [], no_update
        english = str(locale or "").lower().startswith("en")
        if any(not str(value or "").strip() for value in first_values):
            return ["First name is required" if english else "请填写名字"], no_update
        if any(not str(value or "").strip() for value in last_values):
            return ["Last name is required" if english else "请填写姓氏"], no_update
        users = [{"first": first, "last": last} for first, last in zip(first_values, last_values, strict=True)]
        return [], json.dumps({"users": users}, ensure_ascii=False, indent=2)


def register_sortable_callbacks(app):
    app.clientside_callback(
        SORTABLE_REORDER_JS,
        Output("form-sortable-list", "children"),
        Output("form-sortable-event", "data"),
        Output("form-sortable-order", "data"),
        Input("form-sortable-provider", "dragEvent"),
        State("form-sortable-list", "children"),
        State("form-sortable-order", "data"),
        prevent_initial_call=True,
    )

    @app.callback(
        Output("form-sortable-list", "children", allow_duplicate=True),
        Output("form-sortable-order", "data", allow_duplicate=True),
        Output("form-sortable-next", "data"),
        Input("form-sortable-add", "n_clicks"),
        Input({"type": "form-sortable-remove", "index": ALL}, "n_clicks"),
        State("form-sortable-order", "data"),
        State("form-sortable-next", "data"),
        State({"type": "form-sortable-first", "index": ALL}, "id"),
        State({"type": "form-sortable-first", "index": ALL}, "value"),
        State({"type": "form-sortable-last", "index": ALL}, "value"),
        prevent_initial_call=True,
    )
    def edit_sortable_users(_add, _remove, order, next_id, first_ids, first_values, last_values):
        values = {
            field_id["index"]: (first, last) for field_id, first, last in zip(first_ids, first_values, last_values, strict=True)
        }
        ids = [int(sortable_id.removeprefix("form-sortable-")) for sortable_id in order["ids"]]
        if ctx.triggered_id == "form-sortable-add":
            ids.append(next_id)
            next_id += 1
        elif isinstance(ctx.triggered_id, dict):
            user_id = ctx.triggered_id["index"]
            # Mounting or reordering ALL inputs is not a delete click.
            clicked = any(field_id["index"] == user_id and clicks for field_id, clicks in zip(first_ids, _remove, strict=True))
            if not clicked:
                raise PreventUpdate
            if user_id not in ids:
                raise PreventUpdate
            ids.remove(user_id)
        else:
            raise PreventUpdate
        revision = order["revision"] + 1
        return (
            [sortable_row(user_id, index, *values.get(user_id, ("", ""))) for index, user_id in enumerate(ids)],
            {"revision": revision, "ids": [f"form-sortable-{user_id}" for user_id in ids]},
            next_id,
        )

    @app.callback(
        Output("form-sortable-output", "data"),
        Input("form-sortable-submit", "n_clicks"),
        State("form-sortable-order", "data"),
        State({"type": "form-sortable-first", "index": ALL}, "id"),
        State({"type": "form-sortable-first", "index": ALL}, "value"),
        State({"type": "form-sortable-last", "index": ALL}, "value"),
        prevent_initial_call=True,
    )
    def show_sortable_users(_clicks, order, input_ids, first_values, last_values):
        values_by_id = {
            f"form-sortable-{input_id['index']}": {"first": first, "last": last}
            for input_id, first, last in zip(input_ids, first_values, last_values, strict=True)
        }
        return {"users": [values_by_id[user_id] for user_id in order["ids"]]}


def edit_complex_items(items, next_id, trigger):
    if trigger == "form-complex-add":
        items.append({"id": next_id, "subIds": [], "nextSubId": 0})
        return items, next_id + 1
    if not isinstance(trigger, dict):
        raise PreventUpdate
    kind = trigger["type"]
    index = trigger["index"]
    if kind == "form-complex-remove":
        return [item for item in items if item["id"] != index], next_id
    if kind == "form-complex-add-sub":
        item = next((item for item in items if item["id"] == index), None)
        if item is None:
            raise PreventUpdate
        item["subIds"] = [*item["subIds"], item["nextSubId"]]
        item["nextSubId"] += 1
        return items, next_id
    if kind == "form-complex-remove-sub":
        item_id, sub_id = map(int, index.split(":"))
        item = next((item for item in items if item["id"] == item_id), None)
        if item is None or sub_id not in item["subIds"]:
            raise PreventUpdate
        item["subIds"] = [value for value in item["subIds"] if value != sub_id]
        return items, next_id
    raise PreventUpdate


def register_complex_callbacks(app):
    @app.callback(
        Output("form-complex-state", "data"),
        Output("form-complex-items", "children"),
        Input("form-complex-add", "n_clicks"),
        Input({"type": "form-complex-remove", "index": ALL}, "n_clicks"),
        Input({"type": "form-complex-add-sub", "index": ALL}, "n_clicks"),
        Input({"type": "form-complex-remove-sub", "index": ALL}, "n_clicks"),
        State("form-complex-state", "data"),
        State({"type": "form-complex-name", "index": ALL}, "id"),
        State({"type": "form-complex-name", "index": ALL}, "value"),
        State({"type": "form-complex-first", "index": ALL}, "id"),
        State({"type": "form-complex-first", "index": ALL}, "value"),
        State({"type": "form-complex-second", "index": ALL}, "value"),
        prevent_initial_call=True,
    )
    def update_complex(_add, _remove, _add_sub, _remove_sub, state, name_ids, names, first_ids, firsts, seconds):
        values: dict[tuple[int, int | None, str], object] = {
            (field_id["index"], None, "name"): value for field_id, value in zip(name_ids, names, strict=True)
        }
        for field_id, first, second in zip(first_ids, firsts, seconds, strict=True):
            item_id, sub_id = map(int, field_id["index"].split(":"))
            values[(item_id, sub_id, "first")] = first
            values[(item_id, sub_id, "second")] = second

        items = [dict(item) for item in state["items"]]
        next_id = state["nextId"]
        items, next_id = edit_complex_items(items, next_id, ctx.triggered_id)
        return {"items": items, "nextId": next_id}, [complex_item(item, position, values) for position, item in enumerate(items)]

    @app.callback(
        Output("form-complex-output", "code"),
        Input("form-complex-state", "data"),
        Input({"type": "form-complex-name", "index": ALL}, "value"),
        Input({"type": "form-complex-first", "index": ALL}, "value"),
        Input({"type": "form-complex-second", "index": ALL}, "value"),
        State({"type": "form-complex-name", "index": ALL}, "id"),
        State({"type": "form-complex-first", "index": ALL}, "id"),
    )
    def show_complex(state, names, firsts, seconds, name_ids, first_ids):
        values = {field_id["index"]: value for field_id, value in zip(name_ids, names, strict=True)}
        sub_values = {
            field_id["index"]: {"first": first, "second": second}
            for field_id, first, second in zip(first_ids, firsts, seconds, strict=True)
        }
        result = [
            {
                "name": values.get(item["id"]),
                "list": [sub_values.get(f"{item['id']}:{sub_id}", {}) for sub_id in item["subIds"]],
            }
            for item in state["items"]
        ]
        return json.dumps({"items": result}, ensure_ascii=False, indent=2)
