import dash_antd_components as dac

from ..spec import DemoSpec


def basic():
    return dac.Space(
        [
            dac.Icon(icon="HomeOutlined"),
            dac.Icon(icon="SettingFilled"),
            dac.Icon(icon="SmileOutlined"),
            dac.Icon(icon="SyncOutlined", spin=True),
            dac.Icon(icon="SmileOutlined", rotate=180),
            dac.Icon(icon="LoadingOutlined"),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 24},
    )


def two_tone():
    return dac.Space(
        [
            dac.Icon(icon="SmileTwoTone"),
            dac.Icon(icon="HeartTwoTone", twoToneColor="#eb2f96"),
            dac.Icon(icon="CheckCircleTwoTone", twoToneColor="#52c41a"),
            dac.Icon(icon="StarTwoTone", twoToneColor=["#1677ff", "#e6f4ff"]),
        ],
        size="large",
        wrap=True,
        style={"fontSize": 24},
    )


def icon_style():
    return dac.Space(
        [
            dac.Icon(icon="MessageOutlined", style={"fontSize": 16, "color": "#08c"}),
            dac.Icon(icon="HeartFilled", style={"fontSize": 24, "color": "hotpink"}),
            dac.Icon(icon="CompassTwoTone", style={"fontSize": 32}, ariaLabel="compass"),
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
        "通过 icon 指定图标名称；名称后缀区分主题，并支持旋转和旋转动画。",
        basic,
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
