from dash import dcc, get_asset_url, html

import dash_antd_components as dac
from dash_antd_components.icons import CompassTwoTone, HeartFilled, HomeOutlined, StarFilled

from ...spec import DemoSpec
from .catalog import PAGE_SIZE, catalog_grid, filtered_icons

CUSTOM_SVG_PREAMBLE = "from dash import get_asset_url, html"


def catalog():
    records = filtered_icons()[:PAGE_SIZE]
    return html.Div(
        [
            dac.Flex(
                [
                    dac.Segmented(
                        id="icon-catalog-style",
                        options=[
                            {"label": "全部", "value": "all"},
                            {"label": "线框风格", "value": "outlined"},
                            {"label": "实底风格", "value": "filled"},
                            {"label": "双色风格", "value": "twotone"},
                        ],
                        value="all",
                    ),
                    dac.SearchInput(
                        id="icon-catalog-query",
                        placeholder="搜索图标名称",
                        allowClear=True,
                        debounce=500,
                        value="",
                        className="w-full sm:max-w-60",
                    ),
                ],
                gap="middle",
                wrap=True,
                align="center",
                className="mb-6",
            ),
            html.Div(id="icon-catalog-grid", children=catalog_grid(records)),
            dac.Pagination(
                id="icon-catalog-pagination",
                current=1,
                pageSize=PAGE_SIZE,
                total=len(filtered_icons()),
                showSizeChanger=False,
                align="center",
                className="mt-6",
            ),
            dcc.Store(id="icon-catalog-copy-result"),
            dac.Fragment(id="icon-catalog-feedback"),
        ]
    )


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
        "icon-catalog",
        "icon",
        "图标列表",
        "按风格浏览或搜索内置图标，点击图标复制 Python 图标工厂代码。",
        catalog,
        wide=True,
        python_source_by_locale={
            "zh-cn": """import dash_antd_components as dac
from dash_antd_components.icons import ArrowDownOutlined, HomeOutlined

layout = dac.Space([ArrowDownOutlined(), HomeOutlined()], size="large")""",
            "en-us": """import dash_antd_components as dac
from dash_antd_components.icons import ArrowDownOutlined, HomeOutlined

layout = dac.Space([ArrowDownOutlined(), HomeOutlined()], size="large")""",
        },
    ),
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
