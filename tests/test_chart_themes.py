import json
from importlib.resources import files

import pytest

import dash_antd_components as dac

PALETTES = json.loads(files(dac).joinpath("chart-palettes.json").read_text(encoding="utf-8"))


def test_chart_palette_catalog():
    assert PALETTES["default"]["dark"]["background"] == "transparent"
    assert list(PALETTES) == ["default", "academy", "lagoon", "amber", "mint", "coral", "iris"]
    for variants in PALETTES.values():
        assert variants["light"]["background"] != variants["dark"]["background"]
        for palette in variants.values():
            assert len(set(palette["colors"])) == 10


def test_chart_palette_contrast():
    def luminance(hex_color):
        channels = [int(hex_color[i : i + 2], 16) / 255 for i in (1, 3, 5)]
        linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in channels]
        return sum(v * weight for v, weight in zip(linear, (0.2126, 0.7152, 0.0722), strict=True))

    for variants in PALETTES.values():
        for palette in variants.values():
            background = palette["background"]
            # Transparent charts inherit the documentation card surface.
            surface = luminance("#1D1E22" if background == "transparent" else background)
            for color in [palette["text"], palette["secondary"], *palette["colors"]]:
                low, high = sorted((surface, luminance(color)))
                assert (high + 0.05) / (low + 0.05) >= (3 if color in palette["colors"] else 4.5)


@pytest.mark.parametrize("theme", [*PALETTES, "classicDark", {"color": "#008665", "dacDark": {"color": "#42DEAE"}}])
def test_chart_theme_serialization(theme):
    chart = dac.Chart(options={"type": "interval", "theme": theme})
    assert json.loads(json.dumps(chart.to_plotly_json()))["props"]["options"]["theme"] == theme
