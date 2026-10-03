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
