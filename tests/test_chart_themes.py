import json
from importlib.resources import files

import pytest

import dash_antd_components as dac

PALETTES = json.loads(files(dac).joinpath("chart-palettes.json").read_text(encoding="utf-8"))


def test_chart_palette_catalog():
    assert list(PALETTES) == ["default", "academy", "lagoon", "amber", "mint", "coral", "iris"]
    for variants in PALETTES.values():
        assert variants["light"]["background"] != variants["dark"]["background"]
        for palette in variants.values():
            assert len(set(palette["colors"])) == 10


@pytest.mark.parametrize("theme", [*PALETTES, "classicDark", {"color": "#008665", "dacDark": {"color": "#42DEAE"}}])
def test_chart_theme_serialization(theme):
    chart = dac.Chart(options={"type": "interval", "theme": theme})
    assert json.loads(json.dumps(chart.to_plotly_json()))["props"]["options"]["theme"] == theme
