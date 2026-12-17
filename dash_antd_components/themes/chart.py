"""Adaptive G2 themes. The Chart wrapper selects the variant from ConfigProvider."""

from typing import Any, Literal, get_args

ThemeName = Literal["default", "academy", "lagoon", "amber", "mint", "coral", "iris"]
THEMES: tuple[ThemeName, ...] = get_args(ThemeName)

# Canvas, text, ticks, grid, baseline and the categorical series. Keep each
# series in the same position when switching from light to dark.
_LIGHT = {
    "default": ("FFFFFF 172B49 485D78 E6ECF4 BDCADB", "3565ED E35B37 009787 8954D6 D78B08 138DBA D84C89 669935 985E47 607491"),
    "academy": ("FFFFFF 191919 353535 DEDEDE 555555", "245584 BE4B21 08786B 715498 A87312 337F9F AA4775 587733 815342 535F70"),
    "lagoon": ("F2F9FF 123453 365D74 D5E6F2 9AB8CB", "0A719E D26B29 2650A8 009789 B74B80 765BC4 A38714 559342 AE5143 607789"),
    "amber": ("FFFBF1 342B20 625444 EBE2D0 BDAE93", "B56800 295D85 118572 A3433D 7860A4 758329 C25582 378BA4 785440 667385"),
    "mint": ("F1FCF6 143933 3A6057 D2EADC 91BBA9", "008665 5366D6 D65345 93751C 008EB3 A14886 759732 7E55B5 BB713E 506F7A"),
    "coral": ("FFF6F4 45262D 724F55 F0DBD9 CBA29E", "DB5145 236E93 9A50AA 00856F CF8215 545DC7 C03A79 729139 995443 66798B"),
    "iris": ("F9F7FF 2C2544 5E5775 E6E0F3 B7ADCC", "7152D9 D46D2B 00877E C74479 3877C1 81962B A44644 128DAA A67D17 756582"),
}
_DARK = {
    "default": ("15191F F0F3F8 B4BFCE 303944 536071", "799FFF FF8768 40D6B4 BB97FF F8C155 52C6EF FF88BA A5D664 DBA487 A0B3D0"),
    "academy": ("191A1C F2F2F2 CACACA 3A3A3A 888888", "80AEDB E98E64 54BDA8 B59AD5 D7B05C 62B6D6 DE86B3 9FC37A CB9982 AAB5C3"),
    "lagoon": ("101F2C E2F3FF B1C9DE 273F54 547389", "52CAFA FFA15D 849FFF 40D8BA FF8CC1 B89DFF E3C959 A2D974 FF8177 A2B6CA"),
    "amber": ("241F18 FBF1DC D3C3A7 443B2D 746145", "FFBF51 88BAEA 56CBB3 F58475 B59DE6 C3CF6C F090B6 6CC9DD DDAA86 AFBACC"),
    "mint": ("10231F E4FAF3 A9CFC1 234439 497969", "42DEAE 98A6FF FF8B76 EACA6E 60D2F7 F48BBF B2D96B CBA3FF F6AA70 9CBACA"),
    "coral": ("2A1C22 FFEDEF DCBCC3 4B303A 805968", "FF8273 69C1EA D999F1 49D7BB F7BE61 A3A4FF FF84BA BDD575 E8A68B B4C3D4"),
    "iris": ("221E32 FAF6FF CDC6E0 403951 726980", "BEA2FF FFB36B 70DCD1 FF8098 97BEFF DBDE81 FFA484 6DCBE9 E1B85E AFADC9"),
}


def get_theme(name: ThemeName = "default") -> dict[str, Any]:
    """Return a fresh spec. dacDark is merged only for dark ConfigProvider themes."""
    if name not in THEMES:
        raise ValueError(f"Unknown chart theme {name!r}. Choose from {', '.join(THEMES)}.")
    return {**_variant(name, False), "dacDark": _variant(name, True)}


def _variant(name: ThemeName, dark: bool) -> dict[str, Any]:
    surface, series = (_DARK if dark else _LIGHT)[name]
    background, text, secondary, grid, baseline = ("#" + value for value in surface.split())
    colors = ["#" + value for value in series.split()]
    # Extend the palette without changing the first ten category assignments.
    extra = [
        "#" + "".join(f"{round(0.68 * int(color[i:i+2], 16) + 0.32 * int(background[i:i+2], 16)):02X}" for i in (1, 3, 5))
        for color in colors
    ]
    academic = name == "academy"
    return {
        "color": colors[0],
        "category10": colors,
        "category20": colors + extra,
        "view": {"viewFill": background},
        "title": {"titleFill": text, "subtitleFill": secondary},
        "axis": {
            "labelFill": secondary,
            "labelOpacity": 1,
            "titleFill": text,
            "titleOpacity": 1,
            "lineStroke": baseline,
            "tickStroke": baseline,
            "gridStroke": grid,
            "gridStrokeOpacity": 1,
            "gridLineDash": [0, 0] if academic or name == "amber" else [3, 3],
            **({"line": True, "tickLength": 4, "titleFontWeight": "bold"} if academic else {}),
        },
        "legendCategory": {"itemLabelFill": text, "itemValueFill": secondary, "titleFill": text},
        "legendContinuous": {"labelFill": secondary, "titleFill": text},
        "label": {"fill": text},
    }
