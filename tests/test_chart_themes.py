import json

import pytest

import dash_antd_components as dac
from dash_antd_components.themes.chart import THEMES, get_theme


@pytest.mark.parametrize("name", THEMES)
def test_chart_theme_color_order_and_serialization(name):
    theme = get_theme(name)
    assert "type" not in theme
    assert theme["view"] != theme["dacDark"]["view"]
    for variant in [theme, theme["dacDark"]]:
        assert variant["color"] == variant["category10"][0]
        assert variant["category10"] == variant["category20"][:10]
        assert len(set(variant["category20"])) == 20
    chart = dac.Chart(options={"type": "interval", "theme": theme})
    assert json.loads(json.dumps(chart.to_plotly_json()))["props"]["options"]["theme"] == theme


def test_chart_themes_are_independent():
    theme = get_theme()
    theme["category10"].clear()
    theme["axis"]["labelFill"] = "red"
    assert len(get_theme()["category10"]) == 10
    assert get_theme()["axis"]["labelFill"] != "red"
    with pytest.raises(ValueError, match="Unknown chart theme"):
        get_theme("unknown")  # type: ignore[arg-type]
