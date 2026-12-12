import json

from dash import html

import dash_antd_components as dac


def test_grid_layout_serialization():
    items: list[dac.GridLayout.Layout] = [{"i": "a", "x": 0, "y": 0, "w": 4, "h": 2, "minW": 2, "static": False}]
    grid = dac.GridLayout(
        [html.Div(id={"index": 0, "type": "panel"})],
        id="grid",
        responsive=True,
        itemKeys=["a"],
        layouts={"small": items},
        cols={"small": 4},
        breakpoints={"small": 0},
        persistence=True,
        events={"dragStop": True},
    )
    props = grid.to_plotly_json()["props"]
    assert json.loads(json.dumps(props["layouts"])) == {"small": items}
    assert grid._children_props == []
    assert "GridLayout" in dac.__all__
    assert any(
        asset.get("async") == "lazy" and asset.get("relative_package_path") == "async-grid-layout.js" for asset in dac._js_dist
    )
