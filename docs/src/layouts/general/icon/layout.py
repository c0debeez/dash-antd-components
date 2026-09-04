from dash import get_asset_url, html

import dash_antd_components as dac
from dash_antd_components.icons import CompassTwoTone, HeartFilled, HomeOutlined, StarFilled

from ...spec import DemoSpec

CUSTOM_SVG_PREAMBLE = "from dash import get_asset_url, html"


def basic():
    return dac.Space(
        [
            dac.Icon(icon="home-outlined"),
            dac.Icon(icon="twitter-square-filled"),
            dac.Icon(icon="api-twotone"),
            dac.Icon(icon="sync-outlined", spin=True),
            dac.Icon(icon="smile-outlined", rotate=180),
            dac.Icon(icon="loading-outlined"),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 24},
    )


def two_tone():
    return dac.Space(
        [
            dac.Icon(icon="smile-twotone"),
            dac.Icon(icon="heart-twotone", twoToneColor="#eb2f96"),
            dac.Icon(icon="check-circle-twotone", twoToneColor="#52c41a"),
            dac.Icon(icon="star-twotone", twoToneColor=["#1677ff", "#e6f4ff"]),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 14},
    )


def factories():
    return dac.Space(
        [
            HomeOutlined(),
            StarFilled(),
            HeartFilled(style={"color": "hotpink"}),
            CompassTwoTone(twoToneColor=["#1677ff", "#e6f4ff"]),
        ],
        size="large",
        style={"fontSize": 22},
    )


def icon_style():
    return dac.Space(
        [
            dac.Icon(icon="message-outlined", style={"fontSize": 16, "color": "#08c"}),
            dac.Icon(icon="heart-filled", style={"fontSize": 24, "color": "hotpink"}),
            dac.Icon(icon="compass-twotone", style={"fontSize": 32}, ariaLabel="compass"),
        ],
        size="large",
        align="center",
        wrap=True,
    )


def custom_svg():
    return dac.Space(
        [
            dac.Icon(
                html.Img(
                    src=get_asset_url("images/panda.svg"),
                    alt="Panda icon",
                ),
                style={"fontSize": 32},
                ariaLabel="Panda icon",
            ),
            dac.Icon(html.Img(src=get_asset_url("images/heart.svg"))),
            dac.Icon(icon="home-outlined"),
        ],
        size="large",
        align="center",
        wrap=True,
    )


def iconfont():
    return dac.Space(
        [
            dac.IconFont(
                scriptUrl="//at.alicdn.com/t/font_8d5l8fzk5b87iudi.js",
                type="icon-tuichu",
            ),
            dac.IconFont(
                scriptUrl="//at.alicdn.com/t/font_8d5l8fzk5b87iudi.js",
                type="icon-facebook",
                style={"color": "#1877F2"},
            ),
            dac.IconFont(
                scriptUrl="//at.alicdn.com/t/font_8d5l8fzk5b87iudi.js",
                type="icon-twitter",
            ),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 24},
    )


def iconfont_multiple():
    script_urls = [
        "//at.alicdn.com/t/font_1788044_0dwu4guekcwr.js",
        "//at.alicdn.com/t/font_1788592_a5xf2bdic3u.js",
    ]
    return dac.Space(
        [
            dac.IconFont(scriptUrl=script_urls, type="icon-javascript"),
            dac.IconFont(scriptUrl=script_urls, type="icon-java"),
            dac.IconFont(scriptUrl=script_urls, type="icon-shoppingcart"),
            dac.IconFont(scriptUrl=script_urls, type="icon-python"),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 24},
    )


DEMOS = (
    DemoSpec(
        "icon-basic",
        "icon",
        "基本用法",
        "Icon 使用包含主题后缀的 kebab-case 名称，例如 home-outlined、twitter-square-filled 和 api-twotone。",
        basic,
    ),
    DemoSpec(
        "icon-factories",
        "icon",
        "Python 图标工厂",
        "可从 dash_antd_components.icons 导入 React 风格名称；工厂仍返回统一的 Icon 组件。",
        factories,
        python_preamble="from dash_antd_components.icons import CompassTwoTone, HeartFilled, HomeOutlined, StarFilled",
    ),
    DemoSpec(
        "icon-two-tone",
        "icon",
        "多色图标",
        "双色图标通过 twoToneColor 设置主色，或同时设置主色和次色。",
        two_tone,
    ),
    DemoSpec(
        "icon-style",
        "icon",
        "图标样式",
        "通过 style 设置图标大小和颜色，通过 ariaLabel 补充可访问名称。",
        icon_style,
    ),
    DemoSpec(
        "icon-custom-svg",
        "icon",
        "自定义 SVG 图标",
        "通过 children 传入自定义 SVG 内容，使其与 Icon 保持相同的默认尺寸。",
        custom_svg,
        python_preamble=CUSTOM_SVG_PREAMBLE,
    ),
    DemoSpec(
        "icon-iconfont",
        "icon",
        "使用 iconfont.cn",
        "通过 IconFont 的 scriptUrl 和 type 使用 iconfont.cn 项目图标。",
        iconfont,
    ),
    DemoSpec(
        "icon-iconfont-multiple",
        "icon",
        "使用 iconfont.cn 的多个资源",
        "scriptUrl 支持多个资源，重名图标按照资源顺序覆盖。",
        iconfont_multiple,
    ),
)
