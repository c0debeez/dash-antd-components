"""Documentation palettes shared by layout and preference projection."""

from dash_antd_components.ConfigProvider import ConfigProvider

from .fonts import DOCS_FONT_TOKENS

DOCS_LIGHT_THEME: ConfigProvider.Theme = {
    "token": {
        **DOCS_FONT_TOKENS,
        "colorPrimary": "#1677ff",
        "colorBgBase": "#ffffff",
        "colorBgLayout": "#f7f8fa",
        "colorBgContainer": "#ffffff",
        "colorBgElevated": "#ffffff",
        "colorBorder": "#d0d7de",
        "colorBorderSecondary": "#e4e8ec",
        "colorSplit": "#e4e8ec",
        "colorInfoBg": "#edf3f9",
        "colorInfoBorder": "#d8e3ef",
        "colorText": "#24292f",
        "colorTextHeading": "#24292f",
        "colorTextSecondary": "#57606a",
        "colorTextTertiary": "#6e7781",
        "colorTextQuaternary": "#8c959f",
        "colorFillSecondary": "rgba(31, 35, 40, 0.06)",
        "colorFillTertiary": "rgba(31, 35, 40, 0.04)",
        "colorFillQuaternary": "rgba(31, 35, 40, 0.02)",
        "boxShadow": "0 8px 24px rgba(31, 35, 40, 0.10), 0 1px 4px rgba(31, 35, 40, 0.06)",
        "boxShadowSecondary": "0 6px 20px rgba(31, 35, 40, 0.08), 0 1px 3px rgba(31, 35, 40, 0.04)",
    },
    "components": {
        "Layout": {
            "bodyBg": "#f7f8fa",
            "headerBg": "#ffffff",
            "lightSiderBg": "#ffffff",
        },
        "Menu": {
            "itemBg": "#ffffff",
            "subMenuItemBg": "#ffffff",
            "itemColor": "#57606a",
            "itemHoverColor": "#24292f",
            "itemHoverBg": "#f0f3f6",
            "itemSelectedBg": "#e8f1ff",
            "itemSelectedColor": "#0958d9",
        },
        "Input": {
            "activeBg": "#ffffff",
            "hoverBg": "#ffffff",
        },
        "Table": {
            "headerBg": "#f7f8f9",
            "rowHoverBg": "#f7f8f9",
            "borderColor": "#e4e8ec",
        },
    },
}

DOCS_DARK_THEME: ConfigProvider.Theme = {
    "token": {
        **DOCS_FONT_TOKENS,
        "colorPrimary": "#2f81f7",
        "colorLink": "#58a6ff",
        "colorLinkHover": "#79b8ff",
        "colorBgBase": "#0d1117",
        "colorBgLayout": "#0d1117",
        "colorBgContainer": "#161b22",
        "colorBgElevated": "#1c232d",
        "colorBorder": "#30363d",
        "colorBorderSecondary": "#262e38",
        "colorSplit": "#262e38",
        "colorText": "#e6edf3",
        "colorTextHeading": "#e6edf3",
        "colorTextSecondary": "#b8c1cc",
        "colorTextTertiary": "#8b949e",
        "colorTextQuaternary": "#6e7681",
        "colorInfoBg": "#131f2d",
        "colorInfoBorder": "#283b50",
        "colorFillSecondary": "rgba(177, 186, 196, 0.10)",
        "colorFillTertiary": "rgba(177, 186, 196, 0.06)",
        "colorFillQuaternary": "rgba(177, 186, 196, 0.03)",
        "boxShadow": "0 8px 24px rgba(0, 0, 0, 0.32), 0 1px 4px rgba(0, 0, 0, 0.24)",
        "boxShadowSecondary": "0 6px 20px rgba(0, 0, 0, 0.28), 0 1px 3px rgba(0, 0, 0, 0.20)",
    },
    "components": {
        "Layout": {
            "bodyBg": "#0d1117",
            "headerBg": "transparent",
            "lightSiderBg": "#10151c",
            "siderBg": "#10151c",
        },
        "Menu": {
            "itemBg": "#10151c",
            "subMenuItemBg": "#10151c",
            "itemColor": "#b1bac4",
            "itemHoverColor": "#e6edf3",
            "itemHoverBg": "#1b232d",
            "itemSelectedBg": "#172940",
            "itemSelectedColor": "#79b8ff",
            "darkItemBg": "#10151c",
            "darkItemColor": "#b1bac4",
            "darkItemHoverColor": "#e6edf3",
            "darkItemHoverBg": "#1b232d",
            "darkItemSelectedBg": "#172940",
            "darkItemSelectedColor": "#79b8ff",
            "darkPopupBg": "#1c232d",
        },
        "Input": {
            "activeBg": "#161b22",
            "hoverBg": "#161b22",
            "activeBorderColor": "#58a6ff",
            "hoverBorderColor": "#6e7681",
        },
        "Table": {
            "headerBg": "#1c232d",
            "rowHoverBg": "#1b232d",
            "borderColor": "#262e38",
        },
    },
}
