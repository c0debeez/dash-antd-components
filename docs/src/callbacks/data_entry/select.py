"""Callbacks for the corresponding documentation page."""

from __future__ import annotations

from dash import Input, Output

import dash_antd_components as dac

CITY_DATA = {
    "Zhejiang": ["Hangzhou", "Ningbo", "Wenzhou"],
    "Jiangsu": ["Nanjing", "Suzhou", "Zhenjiang"],
}

BIG_DATA_CALLBACK_JS = """function(id) {
    if (!id) return dash_clientside.no_update;
    return Array.from({length: 100000}, (_, index) => ({
        label: `item-${index}`, value: index
    }));
}"""

MOCK_SEARCH_JS = """(function () {
    const id = __ID__;
    const names = __NAMES__;
    let generation = 0;
    let timer;
    let cancelPending;

    return function (search) {
        const client = window.dash_clientside;
        const token = ++generation;
        const query = (search || '').trim().toLowerCase();
        const host = document.getElementById(id);
        clearTimeout(timer);
        if (cancelPending) cancelPending([client.no_update, client.no_update]);
        cancelPending = undefined;
        if (!query) return [[], false];
        client.set_props(id, {options: [], loading: true});

        return new Promise(resolve => {
            cancelPending = resolve;
            timer = setTimeout(() => {
                cancelPending = undefined;
                // Short queries take longer so overlapping responses can arrive out of order.
                setTimeout(() => {
                    if (token !== generation || !host?.isConnected) {
                        resolve([client.no_update, client.no_update]);
                        return;
                    }
                    const matches = names.filter(name => name.toLowerCase().includes(query));
                    resolve([matches.map(name => ({value: name, label: name})), false]);
                }, query.length === 1 ? 1200 : 200);
            }, 250);
        });
    };
})()"""


def mock_search_source(component_id, names):
    import json

    return MOCK_SEARCH_JS.replace("__ID__", json.dumps(component_id)).replace("__NAMES__", json.dumps(names))


def mock_search_callback(component_id, names):
    return f"""app.clientside_callback(
    {mock_search_source(component_id, names)!r},
    Output({component_id!r}, "options"),
    Output({component_id!r}, "loading"),
    Input({component_id!r}, "searchValue"),
)"""


USER_NAMES = ("Alice Chen", "Alicia Perez", "Bella Wang", "Jack Wu", "Lucy Zhao", "Tom Lin")
USER_SEARCH_CALLBACK = mock_search_callback("select-users-search", USER_NAMES)


def register_mock_search(app, component_id, names):
    app.clientside_callback(
        mock_search_source(component_id, names),
        Output(component_id, "options"),
        Output(component_id, "loading"),
        Input(component_id, "searchValue"),
    )


def placement():
    return dac.Flex(
        [
            dac.RadioGroup(
                id="select-placement-control",
                value="topLeft",
                optionType="button",
                options=[{"label": value, "value": value} for value in ("topLeft", "topRight", "bottomLeft", "bottomRight")],
                style={"width": "fit-content"},
            ),
            dac.Select(
                id="select-placement-target",
                defaultValue="HangZhou",
                style={"width": 180},
                popupMatchSelectWidth=False,
                placement="topLeft",
                options=[
                    {"value": "HangZhou", "label": "HangZhou #310000"},
                    {"value": "NingBo", "label": "NingBo #315000"},
                    {"value": "WenZhou", "label": "WenZhou #325000"},
                ],
            ),
        ],
        vertical=True,
        gap="medium",
    )


def register_callbacks(app):
    register_mock_search(app, "select-users-search", USER_NAMES)
    app.clientside_callback(
        BIG_DATA_CALLBACK_JS,
        Output("select-big-data-control", "options"),
        Input("select-big-data-control", "id"),
    )

    @app.callback(Output("select-city", "options"), Output("select-city", "value"), Input("select-province", "value"))
    def update_cities(province):
        cities = CITY_DATA[province]
        return [{"label": city, "value": city} for city in cities], cities[0]

    @app.callback(Output("select-hide-selected", "options"), Input("select-hide-selected", "value"))
    def hide_selected_options(selected):
        options = ["Apples", "Nails", "Bananas", "Helicopters"]
        selected = selected or []
        return [{"label": item, "value": item} for item in options if item not in selected]

    @app.callback(Output("select-placement-target", "placement"), Input("select-placement-control", "value"))
    def update_select_placement(placement):
        return placement

    @app.callback(
        Output("select-state-output", "code"),
        Input("select-state", "value"),
        Input("select-state", "searchValue"),
        Input("select-state", "open"),
        Input("select-state", "n_blur"),
    )
    def show_select_state(value, search_value, open_, n_blur):
        return f"value={value!r}\nsearchValue={search_value!r}\nopen={open_!r}, n_blur={n_blur}"
