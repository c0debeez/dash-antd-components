"""Marquee public contract and lazy registration."""

import json

import dash_antd_components as dac
from plotly.utils import PlotlyJSONEncoder


def test_marquee_serialization():
    marquee = dac.Marquee(
        [dac.Tag("Release", id="release")],
        vertical={"xs": True, "md": False},
        gap={"xs": 8, "md": "large"},
        fadeEdges="rect",
        fadeEdgesSize=["10%", 12],
        styles={"group": {"paddingBlock": 4}},
        classNames={"item": "news"},
        **{"aria-label": "News"},
    )
    props = json.loads(json.dumps(marquee, cls=PlotlyJSONEncoder))["props"]
    assert props["children"][0]["props"]["id"] == "release"
    assert props["vertical"] == {"xs": True, "md": False}
    assert props["fadeEdgesSize"] == ["10%", 12]
    assert props["aria-label"] == "News"
    assert dac.Marquee("Update").to_plotly_json()["props"] == {"children": "Update"}


def test_marquee_shares_utility_chunk():
    chunks = {asset.get("relative_package_path"): asset.get("async") for asset in dac._js_dist}
    assert chunks["async-utilities.js"] == "lazy"
    assert "async-marquee.js" not in chunks
