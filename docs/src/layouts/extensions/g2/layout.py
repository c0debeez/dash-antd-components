from __future__ import annotations

import math

from dash import dcc, html

import dash_antd_components as dac

from ...spec import DemoSpec

SALES_DATA = [
    {"category": "Jan", "value": 38},
    {"category": "Feb", "value": 52},
    {"category": "Mar", "value": 61},
    {"category": "Apr", "value": 45},
    {"category": "May", "value": 72},
]

AUTO_DATA = [
    {"year": "1991", "value": 15468},
    {"year": "1992", "value": 16100},
    {"year": "1993", "value": 15900},
    {"year": "1994", "value": 17409},
    {"year": "1995", "value": 17000},
    {"year": "1996", "value": 31056},
    {"year": "1997", "value": 31982},
    {"year": "1998", "value": 32040},
    {"year": "1999", "value": 33233},
]

OPENAI_PROMPT_SCENARIOS = {
    "revenue-target": {
        "zh-cn": {
            "label": "渠道营收与目标",
            "prompt": "请帮我做一张月度渠道营收分析图。我想比较今年前四个月线上、门店和合作伙伴三个渠道的营收，同时看看每个月是否达到了总营收目标。数据是：1 月线上 42、门店 31、合作伙伴 18，目标 95；2 月线上 48、门店 35、合作伙伴 22，目标 108；3 月线上 55、门店 39、合作伙伴 27，目标 125；4 月线上 61、门店 44、合作伙伴 30，目标 140，单位都是万元。请用分组柱状图展示各渠道营收，再叠加一条平滑的目标折线和数据点。把不同颜色代表的渠道放在图表顶部说明，所有文字使用中文，鼠标移到图形上时能清楚看到月份、渠道和金额。",  # noqa: E501
        },
        "en-us": {
            "label": "Channel revenue and target",
            "prompt": "Please create a monthly channel revenue analysis chart. Compare online, retail, and partner revenue for the first four months and show whether total revenue reached its target. January values are 42, 31, and 18 with a target of 95; February 48, 35, and 22 with a target of 108; March 55, 39, and 27 with a target of 125; April 61, 44, and 30 with a target of 140. Values are in CNY 10k. Use grouped columns and overlay a smooth target line with visible points. Explain the channel colors above the chart, use English text throughout, and show the month, channel, and amount when someone moves the pointer over the chart.",  # noqa: E501
        },
    },
    "customer-growth": {
        "zh-cn": {
            "label": "用户增长趋势",
            "prompt": "请分析产品最近 8 个月的活跃用户增长趋势。1 月到 8 月的月活用户分别为 12.4、13.1、14.8、16.2、18.9、21.5、23.8、27.4 万，付费用户分别为 1.8、2.0、2.3、2.7、3.1、3.8、4.4、5.2 万。用两条平滑的趋势线和浅色填充展示变化，突出 4 月以后增长加速的情况。把两类用户的颜色说明放在图表顶部，人数统一按万人显示，鼠标移到曲线上时显示月份和人数。",  # noqa: E501
        },
        "en-us": {
            "label": "Customer growth trend",
            "prompt": "Analyze active-user growth over the last eight months. Monthly active users from January through August were 12.4, 13.1, 14.8, 16.2, 18.9, 21.5, 23.8, and 27.4 ten-thousand users; paid users were 1.8, 2.0, 2.3, 2.7, 3.1, 3.8, 4.4, and 5.2. Use two smooth trend lines with lightly shaded areas and make the acceleration after April easy to see. Explain the two colors above the chart, display values in ten-thousand users, and show the month and user count when someone points at a line.",  # noqa: E501
        },
    },
    "market-share": {
        "zh-cn": {
            "label": "市场份额构成",
            "prompt": "请展示今年智能家居市场的品牌份额：星云科技 32%、远景智能 24%、启明家居 18%、云栖互联 14%、其他品牌 12%。生成一个环形图，按份额从大到小排列，在每一块外侧显示品牌和百分比，中间留白，并把不同颜色代表的品牌放在右侧说明。颜色要在亮色和暗色页面中都清晰，鼠标移到每一块上时显示中文明细。",  # noqa: E501
        },
        "en-us": {
            "label": "Market share composition",
            "prompt": "Show this year's smart-home market share: Nebula Tech 32%, Horizon Intelligence 24%, Aurora Home 18%, CloudLink 14%, and Other brands 12%. Create a donut chart ordered from largest to smallest, show the brand and percentage outside each section, keep the center open, and explain the brand colors on the right. Colors must remain clear on light and dark pages, and pointing at a section should show its details in English.",  # noqa: E501
        },
    },
    "campaign-performance": {
        "zh-cn": {
            "label": "营销活动投入产出",
            "prompt": "请比较 6 个营销活动的投入、转化率和新增客户数。搜索广告投入 80 万、转化率 6.8%、新增 920 人；短视频 65 万、8.4%、1080 人；内容营销 42 万、5.6%、新增 610 人；线下活动 95 万、4.2%、新增 760 人；邮件营销 18 万、9.1%、新增 380 人；渠道合作 72 万、7.3%、新增 860 人。请用大小不同的圆点展示：从左到右表示投入增加，从下到上表示转化率提高，圆点越大表示新增客户越多，不同活动使用不同颜色。鼠标移到圆点上时显示活动名称和全部数据。",  # noqa: E501
        },
        "en-us": {
            "label": "Campaign investment and return",
            "prompt": "Compare investment, conversion rate, and new customers for six campaigns. Search ads: 80, 6.8%, 920; short video: 65, 8.4%, 1080; content marketing: 42, 5.6%, 610; events: 95, 4.2%, 760; email: 18, 9.1%, 380; partnerships: 72, 7.3%, 860. Investment is in CNY 10k. Use circles of different sizes: moving from left to right means higher investment, moving upward means a better conversion rate, and a larger circle means more new customers. Give each campaign a different color and show all details when someone points at a circle.",  # noqa: E501
        },
    },
    "service-heatmap": {
        "zh-cn": {
            "label": "客服工单热力分布",
            "prompt": "请用表格状的色块图比较周一到周日五个时段的客服工单量。清晨为 18、16、20、22、25、30、28；上午为 42、45、39、51、58、36、32；中午为 55、61、57、63、68、49、46；下午为 64、70、66、74、82、58、53；晚间为 38、44、41、47、56、72、69。星期从左到右排列，时段从上到下排列，工单越多颜色越深，并在旁边说明颜色与工单数量的关系。鼠标移到色块上时显示星期、时段和数量。",  # noqa: E501
        },
        "en-us": {
            "label": "Support ticket heatmap",
            "prompt": "Use a grid of colored blocks to compare support-ticket counts across five time periods from Monday through Sunday. Early morning: 18, 16, 20, 22, 25, 30, 28; morning: 42, 45, 39, 51, 58, 36, 32; noon: 55, 61, 57, 63, 68, 49, 46; afternoon: 64, 70, 66, 74, 82, 58, 53; evening: 38, 44, 41, 47, 56, 72, 69. Arrange weekdays from left to right and time periods from top to bottom, with darker blocks for more tickets. Explain the relationship between color and ticket count beside the chart, and show the weekday, time period, and count when someone points at a block.",  # noqa: E501
        },
    },
}
OPENAI_CHART_PROMPT = OPENAI_PROMPT_SCENARIOS["revenue-target"]["zh-cn"]["prompt"]
OPENAI_CHART_PROMPT_EN = OPENAI_PROMPT_SCENARIOS["revenue-target"]["en-us"]["prompt"]
OPENAI_FORMAT_HINT = "选择场景或直接输入自然语言，说明分析问题、单位和期望图形。"


AREA_DATA = [
    {"year": "1991", "value": 15468},
    {"year": "1992", "value": 16100},
    {"year": "1993", "value": 15900},
    {"year": "1994", "value": 17409},
    {"year": "1995", "value": 17000},
    {"year": "1996", "value": 31056},
    {"year": "1997", "value": 31982},
    {"year": "1998", "value": 32040},
    {"year": "1999", "value": 33233},
]

SANKEY_DATA = [
    {"source": "访问", "target": "浏览商品", "value": 1200},
    {"source": "访问", "target": "直接离开", "value": 300},
    {"source": "浏览商品", "target": "加入购物车", "value": 720},
    {"source": "浏览商品", "target": "直接购买", "value": 180},
    {"source": "浏览商品", "target": "直接离开", "value": 300},
    {"source": "加入购物车", "target": "提交订单", "value": 540},
    {"source": "加入购物车", "target": "放弃购买", "value": 180},
    {"source": "直接购买", "target": "提交订单", "value": 150},
    {"source": "直接购买", "target": "放弃购买", "value": 30},
    {"source": "提交订单", "target": "支付成功", "value": 610},
    {"source": "提交订单", "target": "取消订单", "value": 80},
]

SUNBURST_DATA = {
    "label": "root",
    "children": [
        {
            "label": "类别 1",
            "children": [
                {
                    "label": "类别 1.1",
                    "children": [
                        {
                            "label": "类别 1.1.1",
                            "children": [
                                {
                                    "label": "类别 1.1.1.1",
                                    "children": [{"label": "类别 1.1.1.1.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                                    "uv": 0,
                                    "sum": 1,
                                    "count": 0,
                                }
                            ],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        }
                    ],
                    "uv": 0,
                    "sum": 1,
                    "count": 0,
                }
            ],
            "uv": 0,
            "sum": 1,
            "count": 0,
        },
        {
            "label": "类别 2",
            "children": [
                {
                    "label": "类别 2.1",
                    "children": [
                        {
                            "label": "类别 2.1.1",
                            "children": [
                                {
                                    "label": "类别 2.1.1.1",
                                    "children": [
                                        {
                                            "label": "类别 2.1.1.1.1",
                                            "value": "口碑-本地生活事业部-东成西就大区-大中台-运营",
                                            "children": [
                                                {
                                                    "label": "类别 2.1.1.1.1.1",
                                                    "children": None,
                                                    "uv": 1,
                                                    "sum": 1,
                                                    "count": 0,
                                                },
                                                {
                                                    "label": "类别 2.1.1.1.1.2",
                                                    "children": None,
                                                    "uv": 1,
                                                    "sum": 1,
                                                    "count": 0,
                                                },
                                            ],
                                            "uv": 1,
                                            "sum": 3,
                                            "count": 0,
                                        }
                                    ],
                                    "uv": 1,
                                    "sum": 4,
                                    "count": 0,
                                },
                                {"label": "类别 2.1.1.2", "children": None, "uv": 1, "sum": 1, "count": 0},
                            ],
                            "uv": 0,
                            "sum": 5,
                            "count": 0,
                        },
                        {
                            "label": "类别 2.1.2",
                            "children": [
                                {"label": "类别 2.1.2.1", "children": None, "uv": 1, "sum": 1, "count": 0},
                                {
                                    "label": "类别 2.1.2.2",
                                    "children": [{"label": "类别 2.1.2.2.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                                    "uv": 0,
                                    "sum": 1,
                                    "count": 0,
                                },
                            ],
                            "uv": 0,
                            "sum": 2,
                            "count": 0,
                        },
                        {
                            "label": "类别 2.1.3",
                            "children": [{"label": "类别 2.1.3.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        },
                        {
                            "label": "类别 2.1.4",
                            "children": [{"label": "类别 2.1.4.1", "children": None, "uv": 2, "sum": 2, "count": 0}],
                            "uv": 0,
                            "sum": 2,
                            "count": 0,
                        },
                        {"label": "类别 2.1.5", "children": None, "uv": 1, "sum": 1, "count": 0},
                    ],
                    "uv": 1,
                    "sum": 12,
                    "count": 0,
                },
                {
                    "label": "类别 2.2",
                    "children": [{"label": "类别 2.2.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                    "uv": 1,
                    "sum": 2,
                    "count": 0,
                },
                {"label": "类别 2.3", "children": None, "uv": 1, "sum": 1, "count": 0},
                {
                    "label": "类别 2.4",
                    "children": [
                        {
                            "label": "类别 2.4.1",
                            "children": [{"label": "类别 2.4.1.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        }
                    ],
                    "uv": 0,
                    "sum": 1,
                    "count": 0,
                },
                {
                    "label": "类别 2.5",
                    "children": [{"label": "类别 2.5.1", "children": None, "uv": 3, "sum": 3, "count": 0}],
                    "uv": 0,
                    "sum": 3,
                    "count": 0,
                },
            ],
            "uv": 1,
            "sum": 20,
            "count": 0,
        },
        {
            "label": "类别 3",
            "children": [
                {
                    "label": "类别 3.1",
                    "children": [
                        {
                            "label": "类别 3.1.1",
                            "children": [
                                {
                                    "label": "类别 3.1.1.1",
                                    "children": [
                                        {
                                            "label": "类别 3.1.1.1.1",
                                            "children": [
                                                {
                                                    "label": "类别 3.1.1.1.1.1",
                                                    "children": None,
                                                    "uv": 1,
                                                    "sum": 1,
                                                    "count": 0,
                                                }
                                            ],
                                            "uv": 0,
                                            "sum": 1,
                                            "count": 0,
                                        }
                                    ],
                                    "uv": 0,
                                    "sum": 1,
                                    "count": 0,
                                },
                                {
                                    "label": "类别 3.1.1.2",
                                    "children": [
                                        {
                                            "label": "类别 3.1.1.2.1",
                                            "children": [
                                                {
                                                    "label": "类别 3.1.1.2.1.1",
                                                    "children": None,
                                                    "uv": 2,
                                                    "sum": 2,
                                                    "count": 0,
                                                }
                                            ],
                                            "uv": 0,
                                            "sum": 2,
                                            "count": 0,
                                        }
                                    ],
                                    "uv": 1,
                                    "sum": 3,
                                    "count": 0,
                                },
                            ],
                            "uv": 0,
                            "sum": 4,
                            "count": 0,
                        },
                        {
                            "label": "类别 3.1.2",
                            "children": [
                                {"label": "类别 3.1.2.1", "children": None, "uv": 3, "sum": 3, "count": 0},
                                {
                                    "label": "类别 3.1.2.2",
                                    "children": [
                                        {
                                            "_id": "数据产品&运营",
                                            "label": "数据产品&运营",
                                            "value": "蚂蚁金服-平台数据技术事业群-数据平台部-数据资产平台-数据产品&运营",
                                            "children": None,
                                            "uv": 1,
                                            "sum": 1,
                                            "count": 0,
                                        }
                                    ],
                                    "uv": 0,
                                    "sum": 1,
                                    "count": 0,
                                },
                            ],
                            "uv": 0,
                            "sum": 4,
                            "count": 0,
                        },
                    ],
                    "uv": 0,
                    "sum": 8,
                    "count": 0,
                },
                {
                    "label": "类别 3.2",
                    "children": [
                        {
                            "label": "类别 3.2.1",
                            "children": [
                                {"label": "类别 3.2.1.1", "children": None, "uv": 1, "sum": 1, "count": 0},
                                {
                                    "label": "类别 3.2.1.2",
                                    "children": [
                                        {"label": "类别 3.2.1.2.1", "children": None, "uv": 1, "sum": 1, "count": 0},
                                        {
                                            "label": "类别 3.2.1.2.2",
                                            "children": [
                                                {
                                                    "_id": "城市民生运营",
                                                    "label": "城市民生运营",
                                                    "value": (
                                                        "蚂蚁金服-支付宝事业群-商家服务及开放平台事业部-"
                                                        "公共服务部-运营部-城市民生运营"
                                                    ),
                                                    "children": None,
                                                    "uv": 1,
                                                    "sum": 1,
                                                    "count": 0,
                                                }
                                            ],
                                            "uv": 0,
                                            "sum": 1,
                                            "count": 0,
                                        },
                                    ],
                                    "uv": 1,
                                    "sum": 3,
                                    "count": 0,
                                },
                            ],
                            "uv": 0,
                            "sum": 4,
                            "count": 0,
                        }
                    ],
                    "uv": 0,
                    "sum": 4,
                    "count": 0,
                },
                {
                    "label": "类别 3.3",
                    "children": [
                        {
                            "label": "类别 3.3.1",
                            "children": [{"label": "类别 3.3.1.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        }
                    ],
                    "uv": 1,
                    "sum": 2,
                    "count": 0,
                },
                {
                    "label": "类别 3.4",
                    "children": [
                        {
                            "label": "类别 3.4.1",
                            "children": [
                                {"label": "类别 3.4.1.1", "children": None, "uv": 1, "sum": 1, "count": 0},
                                {"label": "3.4.1.2", "children": None, "uv": 1, "sum": 1, "count": 0},
                            ],
                            "uv": 0,
                            "sum": 2,
                            "count": 0,
                        },
                        {"label": "类别 3.4.2", "children": None, "uv": 1, "sum": 1, "count": 0},
                        {
                            "label": "类别 3.4.3",
                            "children": [{"label": "类别 3.4.3.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        },
                    ],
                    "uv": 0,
                    "sum": 4,
                    "count": 0,
                },
                {
                    "label": "类别 3.5",
                    "children": [
                        {
                            "label": "类别 3.5.1",
                            "children": [{"label": "类别 3.5.1.1", "children": None, "uv": 2, "sum": 2, "count": 0}],
                            "uv": 0,
                            "sum": 2,
                            "count": 0,
                        },
                        {
                            "label": "类别 3.5.2",
                            "children": [{"label": "类别 3.5.2.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        },
                    ],
                    "uv": 0,
                    "sum": 3,
                    "count": 0,
                },
                {
                    "label": "类别 3.6",
                    "children": [
                        {
                            "label": "类别 3.6.1",
                            "children": [
                                {"label": "类别 3.6.1.1", "children": None, "uv": 1, "sum": 1, "count": 0},
                                {"label": "类别 3.6.1.2", "children": None, "uv": 1, "sum": 1, "count": 0},
                            ],
                            "uv": 0,
                            "sum": 2,
                            "count": 0,
                        }
                    ],
                    "uv": 1,
                    "sum": 3,
                    "count": 0,
                },
                {
                    "label": "类别 3.7",
                    "children": [
                        {
                            "label": "类别 3.7.1",
                            "children": [
                                {
                                    "label": "类别 3.7.1.1",
                                    "children": [{"label": "类别 3.7.1.1.1", "children": None, "uv": 1, "sum": 1, "count": 0}],
                                    "uv": 0,
                                    "sum": 1,
                                    "count": 0,
                                }
                            ],
                            "uv": 0,
                            "sum": 1,
                            "count": 0,
                        }
                    ],
                    "uv": 0,
                    "sum": 1,
                    "count": 0,
                },
            ],
            "uv": 0,
            "sum": 25,
            "count": 0,
        },
    ],
}

HEATMAP_DAYS = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
HEATMAP_PERIODS = ["清晨", "上午", "中午", "下午", "晚间"]
HEATMAP_VALUES = [
    [18, 42, 55, 48, 32],
    [22, 58, 71, 66, 38],
    [16, 47, 68, 74, 45],
    [25, 63, 79, 70, 52],
    [28, 72, 84, 77, 68],
    [44, 61, 73, 82, 91],
    [39, 54, 64, 76, 85],
]
HEATMAP_DATA = [
    {"day": day, "period": period, "value": HEATMAP_VALUES[day_index][period_index]}
    for day_index, day in enumerate(HEATMAP_DAYS)
    for period_index, period in enumerate(HEATMAP_PERIODS)
]

RADAR_DATA = [
    {"item": "设计", "product": "产品 A", "score": 70},
    {"item": "开发", "product": "产品 A", "score": 60},
    {"item": "市场", "product": "产品 A", "score": 50},
    {"item": "用户", "product": "产品 A", "score": 40},
    {"item": "测试", "product": "产品 A", "score": 60},
    {"item": "支持", "product": "产品 A", "score": 30},
    {"item": "设计", "product": "产品 B", "score": 30},
    {"item": "开发", "product": "产品 B", "score": 70},
    {"item": "市场", "product": "产品 B", "score": 60},
    {"item": "用户", "product": "产品 B", "score": 50},
    {"item": "测试", "product": "产品 B", "score": 70},
    {"item": "支持", "product": "产品 B", "score": 40},
]

SCATTER_CHART_DATA = [
    {"gender": "女性", "height": 152, "weight": 44},
    {"gender": "女性", "height": 156, "weight": 48},
    {"gender": "女性", "height": 160, "weight": 52},
    {"gender": "女性", "height": 164, "weight": 55},
    {"gender": "女性", "height": 168, "weight": 61},
    {"gender": "女性", "height": 172, "weight": 65},
    {"gender": "男性", "height": 165, "weight": 58},
    {"gender": "男性", "height": 169, "weight": 63},
    {"gender": "男性", "height": 173, "weight": 68},
    {"gender": "男性", "height": 177, "weight": 74},
    {"gender": "男性", "height": 181, "weight": 81},
    {"gender": "男性", "height": 185, "weight": 86},
]

LINE_POINT_DATA = [
    {"month": "一月", "value": 18},
    {"month": "二月", "value": 26},
    {"month": "三月", "value": 22},
    {"month": "四月", "value": 34},
    {"month": "五月", "value": 31},
    {"month": "六月", "value": 43},
    {"month": "七月", "value": 48},
]

PIE_DATA = [
    {"item": "分类一", "value": 40},
    {"item": "分类二", "value": 21},
    {"item": "分类三", "value": 17},
    {"item": "分类四", "value": 13},
    {"item": "分类五", "value": 9},
]

SCATTER_DATA = [
    {"name": "Alpha", "x": 12, "y": 28, "group": "A"},
    {"name": "Beta", "x": 19, "y": 43, "group": "A"},
    {"name": "Gamma", "x": 31, "y": 35, "group": "B"},
    {"name": "Delta", "x": 42, "y": 58, "group": "B"},
    {"name": "Epsilon", "x": 53, "y": 47, "group": "C"},
]

LINKED_DATA = [
    {
        "category": "Jan",
        "sales": 38,
        "trend": [
            {"week": "第 1 周", "sales": 7},
            {"week": "第 2 周", "sales": 9},
            {"week": "第 3 周", "sales": 10},
            {"week": "第 4 周", "sales": 12},
        ],
    },
    {
        "category": "Feb",
        "sales": 52,
        "trend": [
            {"week": "第 1 周", "sales": 11},
            {"week": "第 2 周", "sales": 12},
            {"week": "第 3 周", "sales": 13},
            {"week": "第 4 周", "sales": 16},
        ],
    },
    {
        "category": "Mar",
        "sales": 61,
        "trend": [
            {"week": "第 1 周", "sales": 13},
            {"week": "第 2 周", "sales": 14},
            {"week": "第 3 周", "sales": 16},
            {"week": "第 4 周", "sales": 18},
        ],
    },
    {
        "category": "Apr",
        "sales": 45,
        "trend": [
            {"week": "第 1 周", "sales": 12},
            {"week": "第 2 周", "sales": 10},
            {"week": "第 3 周", "sales": 11},
            {"week": "第 4 周", "sales": 12},
        ],
    },
    {
        "category": "May",
        "sales": 72,
        "trend": [
            {"week": "第 1 周", "sales": 14},
            {"week": "第 2 周", "sales": 17},
            {"week": "第 3 周", "sales": 19},
            {"week": "第 4 周", "sales": 22},
        ],
    },
]


def tooltip_items(*items):
    return {
        "title": False,
        "items": [{"field": field, "name": name} for field, name in items],
    }


def basic():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "basic"},
        options={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value", "color": "category"},
            "axis": {"y": {"title": "销售额"}},
            "tooltip": tooltip_items(("category", "月份"), ("value", "销售额")),
        },
        style={"height": 360},
    )


def image_export():
    return dac.G2(
        options={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value", "color": "category"},
            "axis": {"y": {"title": "销售额"}},
            "tooltip": tooltip_items(("category", "月份"), ("value", "销售额")),
        },
        export={"format": "png"},
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def auto_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "auto"},
        options={"type": "auto", "data": AUTO_DATA},
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def openai_generated_chart():
    return dac.Flex(
        [
            dac.Select(
                id="g2-openai-scenario",
                value="revenue-target",
                options=[
                    {"label": scenario["zh-cn"]["label"], "value": key} for key, scenario in OPENAI_PROMPT_SCENARIOS.items()
                ],
                style={"width": 280},
            ),
            dac.TextAreaInput(
                id="g2-openai-prompt",
                value=OPENAI_CHART_PROMPT,
                placeholder="描述分析问题，并提供数据、单位和期望图形；支持自然语言、表格、列表或 JSON",
                autoSize={"minRows": 3, "maxRows": 6},
                maxLength=4000,
                readOnly=False,
                showCount=True,
            ),
            dac.Text(OPENAI_FORMAT_HINT, id="g2-openai-hint", type="secondary"),
            dac.Flex(
                [
                    dac.Button(
                        "生成图表",
                        id="g2-openai-generate",
                        type="primary",
                        icon=dac.Icon(icon="open-ai-outlined"),
                    ),
                    dac.Button(
                        "查看代码",
                        id="g2-openai-view-code",
                        icon=dac.Icon(icon="code-outlined"),
                        disabled=True,
                    ),
                    dac.Fragment(id="g2-openai-message"),
                ],
                align="center",
                gap="small",
                wrap=True,
            ),
            html.Div(
                dac.Empty(description="输入图表需求后生成 G2 图表"),
                id="g2-openai-result",
                className="min-h-[360px]",
            ),
            dcc.Store(id="g2-openai-code", storage_type="memory"),
            dac.Modal(
                dac.Prism(
                    id="g2-openai-code-prism",
                    code="",
                    language="python",
                    copyable=True,
                    showLineNumbers=True,
                    style={"maxHeight": "60vh", "margin": 0, "overflow": "auto"},
                ),
                id="g2-openai-code-modal",
                title="当前 G2 图表代码",
                open=False,
                footer=None,
                width=800,
            ),
        ],
        vertical=True,
        gap="middle",
    )


def openai_example_source(prompt, generate_label, empty_text, success_text):
    return f"""import json
from os import getenv

from dash import Input, Output, State, html, no_update
from openai import AsyncOpenAI

import dash_antd_components as dac
from dash_antd_components.prompts.g2 import system_prompt

PROMPT = {prompt!r}
client = AsyncOpenAI()

layout = dac.Flex(
    [
        dac.TextAreaInput(
            id="g2-openai-prompt",
            value=PROMPT,
            autoSize={{"minRows": 3, "maxRows": 6}},
        ),
        dac.Button({generate_label!r}, id="g2-openai-generate", type="primary"),
        dac.Fragment(id="g2-openai-message"),
        html.Div({empty_text!r}, id="g2-openai-result"),
    ],
    vertical=True,
    gap="middle",
)


@app.callback(
    Output("g2-openai-result", "children"),
    Output("g2-openai-message", "children"),
    Input("g2-openai-generate", "n_clicks"),
    State("g2-openai-prompt", "value"),
    running=[(Output("g2-openai-generate", "loading"), True, False)],
    prevent_initial_call=True,
)
async def generate_openai_chart(n_clicks, prompt):
    if not n_clicks or not prompt:
        return no_update, no_update

    completion = await client.chat.completions.create(
        model=getenv("OPENAI_MODEL", "gpt-5-mini"),
        messages=[
            {{"role": "system", "content": system_prompt}},
            {{"role": "user", "content": prompt}},
        ],
        response_format={{"type": "json_object"}},
    )
    options = json.loads(completion.choices[0].message.content or "{{}}")
    return (
        dac.G2(
            options=options,
            export={{"format": "png", "filename": "g2-openai-chart"}},
            responsive=True,
            style={{"height": 400, "width": "100%"}},
        ),
        dac.Message({success_text!r}, type="success"),
    )
"""


G2_OPENAI_SOURCES = {
    "zh-cn": openai_example_source(
        OPENAI_CHART_PROMPT,
        "生成图表",
        "输入图表需求后生成 G2 图表",
        "G2 图表已生成",
    ),
    "en-us": openai_example_source(
        OPENAI_CHART_PROMPT_EN,
        "Generate with OpenAI",
        "Enter a chart requirement to generate a G2 chart",
        "G2 chart generated",
    ),
}


def area_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "area"},
        options={
            "type": "view",
            "data": AREA_DATA,
            "scale": {"x": {"range": [0, 1]}, "y": {"domain": [10000, 35000], "nice": False}},
            "axis": {"x": {"title": "年份"}, "y": {"title": "数值"}},
            "children": [
                {
                    "type": "area",
                    "clip": True,
                    "encode": {"x": "year", "y": "value", "y1": 10000, "shape": "smooth"},
                    "style": {"fillOpacity": 0.3},
                    "tooltip": tooltip_items(("year", "年份"), ("value", "数值")),
                },
                {
                    "type": "line",
                    "encode": {"x": "year", "y": "value", "shape": "smooth"},
                    "style": {"lineWidth": 2},
                    "tooltip": False,
                },
            ],
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def sankey_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "sankey"},
        options={
            "type": "sankey",
            "data": SANKEY_DATA,
            "layout": {"nodeAlign": "center", "nodePadding": 0.04},
            "style": {
                "labelSpacing": 4,
                "labelFontWeight": 500,
                "nodeStrokeWidth": 1.2,
                "linkFillOpacity": 0.35,
            },
            "tooltip": tooltip_items(("source", "来源"), ("target", "去向"), ("value", "流量")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def sunburst_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "sunburst"},
        options={
            "type": "sunburst",
            "data": {"value": SUNBURST_DATA},
            "encode": {"value": "sum"},
            "animate": {"enter": {"type": "waveIn"}},
            "interaction": {
                "drillDown": {
                    "breadCrumb": {"rootText": "root"},
                    "isFixedColor": True,
                }
            },
        },
        responsive=True,
        style={"height": 440, "width": "100%"},
    )


def heatmap_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "heatmap"},
        options={
            "type": "cell",
            "data": HEATMAP_DATA,
            "encode": {"x": "day", "y": "period", "color": "value"},
            "scale": {
                "x": {"domain": HEATMAP_DAYS},
                "y": {"domain": list(reversed(HEATMAP_PERIODS))},
                "color": {"type": "sequential", "range": ["#91caff", "#1677ff", "#10239e"]},
            },
            "legend": {"color": {"title": "活跃度"}},
            "axis": {"x": {"title": "星期"}, "y": {"title": "时段"}},
            "style": {"inset": 2, "radius": 4},
            "tooltip": tooltip_items(("day", "星期"), ("period", "时段"), ("value", "活跃度")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def radar_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "radar"},
        options={
            "type": "view",
            "data": RADAR_DATA,
            "coordinate": {"type": "polar"},
            "scale": {"x": {"padding": 0.5, "align": 0}, "y": {"domainMax": 80, "tickCount": 5}},
            "axis": {"x": {"grid": True}, "y": {"title": False, "zIndex": 1}},
            "children": [
                {
                    "type": "area",
                    "encode": {"x": "item", "y": "score", "color": "product", "shape": "smooth"},
                    "style": {"fillOpacity": 0.25},
                    "tooltip": False,
                },
                {
                    "type": "line",
                    "encode": {"x": "item", "y": "score", "color": "product", "shape": "smooth"},
                    "style": {"lineWidth": 2},
                    "tooltip": False,
                },
                {
                    "type": "point",
                    "encode": {"x": "item", "y": "score", "color": "product", "shape": "point"},
                    "style": {"size": 4},
                    "tooltip": tooltip_items(("item", "指标"), ("product", "产品"), ("score", "得分")),
                },
            ],
        },
        responsive=True,
        style={"height": 420, "width": "100%"},
    )


def scatter_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "scatter"},
        options={
            "type": "point",
            "data": SCATTER_CHART_DATA,
            "encode": {"x": "height", "y": "weight", "color": "gender", "shape": "point", "size": 7},
            "scale": {"x": {"nice": True}, "y": {"nice": True}},
            "axis": {"x": {"title": "身高 (cm)"}, "y": {"title": "体重 (kg)"}},
            "style": {"fillOpacity": 0.8},
            "tooltip": tooltip_items(("gender", "性别"), ("height", "身高 (cm)"), ("weight", "体重 (kg)")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def line_point_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "line-point"},
        options={
            "type": "view",
            "data": LINE_POINT_DATA,
            "axis": {"x": {"title": "月份"}, "y": {"title": "活跃用户（千）"}},
            "children": [
                {
                    "type": "line",
                    "encode": {"x": "month", "y": "value", "shape": "smooth"},
                    "style": {"lineWidth": 3},
                    "tooltip": False,
                },
                {
                    "type": "point",
                    "encode": {"x": "month", "y": "value", "shape": "point", "size": 6},
                    "style": {"lineWidth": 2},
                    "tooltip": tooltip_items(("month", "月份"), ("value", "活跃用户（千）")),
                },
            ],
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def pie_chart():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "pie"},
        options={
            "type": "interval",
            "data": PIE_DATA,
            "coordinate": {"type": "theta", "outerRadius": 0.8},
            "transform": [{"type": "stackY"}],
            "encode": {"y": "value", "color": "item"},
            "legend": {"color": {"position": "bottom", "layout": {"justifyContent": "center"}}},
            "labels": [{"text": "item", "position": "outside"}],
            "tooltip": tooltip_items(("item", "分类"), ("value", "占比")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def realtime_update():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "realtime"},
                options=_realtime_options(0),
                responsive=True,
                style={"height": 320},
            ),
            dcc.Interval(id="g2-realtime-timer", interval=1000),
        ],
        vertical=True,
        gap="medium",
    )


def _realtime_data(n_intervals):
    current = int(n_intervals or 0)
    return [
        {
            "position": slot,
            "load": round(
                52 + 18 * math.sin((current + slot) / 4.5) + 8 * math.sin((current + slot) / 1.8),
                1,
            ),
        }
        for slot in range(12)
    ]


def _realtime_options(n_intervals):
    return {
        "type": "line",
        "data": _realtime_data(n_intervals),
        "encode": {
            "x": "position",
            "y": "load",
            "key": "realtime-load",
            "updateEasing": "linear",
        },
        "scale": {
            "x": {"domain": [0, 11], "nice": False},
            "y": {"domain": [0, 100], "nice": False},
        },
        "axis": {
            "x": {"title": "采样位置"},
            "y": {"title": "负载 (%)"},
        },
        "style": {"stroke": "#1677ff", "lineWidth": 3},
        "tooltip": tooltip_items(("position", "采样位置"), ("load", "负载 (%)")),
    }


REALTIME_CALLBACK = """from dash import Patch


@app.callback(
    Output({"type": "g2-theme-chart", "index": "realtime"}, "options"),
    Input("g2-realtime-timer", "n_intervals"),
)
def update_realtime_chart(n_intervals):
    patched_options = Patch()
    patched_options["data"] = _realtime_data(n_intervals)
    return patched_options
"""


def events():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "events"},
                options={
                    "type": "point",
                    "data": SCATTER_DATA,
                    "encode": {"x": "x", "y": "y", "color": "group", "shape": "point"},
                    "style": {"r": 8, "cursor": "pointer"},
                    "tooltip": tooltip_items(
                        ("name", "名称"),
                        ("x", "X 坐标"),
                        ("y", "Y 坐标"),
                        ("group", "分组"),
                    ),
                    "interaction": {
                        "elementSelect": {"single": True},
                        "brushHighlight": True,
                    },
                },
                clear_on_unhover=True,
                style={"height": 360},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": html.Div(
                            dac.Prism(
                                "点击、悬停或拖拽选择数据点",
                                id="g2-events-output",
                                language="json",
                                theme="system",
                            ),
                            # Hover updates replace the callback payload. Reserving this
                            # space prevents its changing height from resizing the page
                            # (and therefore an auto-fit chart) on every hover.
                            style={"height": 240, "overflow": "auto"},
                        ),
                    }
                ],
                bordered=False,
                expandIconPlacement="end",
            ),
        ],
        vertical=True,
        gap="medium",
    )


EVENT_CALLBACK = """@app.callback(
    Output("g2-events-output", "code"),
    Input({"type": "g2-theme-chart", "index": "events"}, "clickData"),
    Input({"type": "g2-theme-chart", "index": "events"}, "hoverData"),
    Input({"type": "g2-theme-chart", "index": "events"}, "selectedData"),
)
def show_chart_events(click_data, hover_data, selected_data):
    return json.dumps(
        {
            "clickData": click_data,
            "hoverData": hover_data,
            "selectedData": selected_data,
        },
        ensure_ascii=False,
        indent=2,
    )
"""


def _linked_detail_options(datum=None):
    return {
        "type": "area",
        "data": datum.get("trend", []) if datum else [],
        "encode": {"x": "week", "y": "sales", "shape": "smooth"},
        "scale": {"y": {"domainMin": 0}},
        "axis": {
            "x": {"title": "周次"},
            "y": {"title": "销售额"},
        },
        "style": {"fill": "#36cfc9", "fillOpacity": 0.35, "lineWidth": 3},
        "tooltip": tooltip_items(("week", "周次"), ("sales", "销售额")),
    }


def linked_charts():
    return dac.Flex(
        [
            dac.G2(
                id={"type": "g2-theme-chart", "index": "linked-source"},
                options={
                    "type": "interval",
                    "data": LINKED_DATA,
                    "encode": {"x": "category", "y": "sales", "color": "category"},
                    "scale": {"y": {"domainMin": 0}},
                    "axis": {"y": {"title": "月销售额"}},
                    "interaction": {"elementSelect": {"single": True}},
                    "tooltip": tooltip_items(("category", "月份"), ("sales", "月销售额")),
                },
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
            dac.G2(
                id={"type": "g2-theme-chart", "index": "linked-detail"},
                options=_linked_detail_options(LINKED_DATA[0]),
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
        ],
        gap="large",
        wrap=True,
    )


LINKED_CALLBACK = '''app.clientside_callback(
    """
    function (clickData) {
        const datum = clickData && clickData.data;
        const english = document.documentElement.lang === "en-us";
        return {
            type: "area",
            data: datum && Array.isArray(datum.trend) ? datum.trend : [],
            encode: {x: "week", y: "sales", shape: "smooth"},
            scale: {y: {domainMin: 0}},
            axis: {
                x: {title: english ? "Week" : "周次"},
                y: {title: english ? "Sales" : "销售额"},
            },
            style: {fill: "#36cfc9", fillOpacity: 0.35, lineWidth: 3},
            tooltip: {
                title: false,
                items: [
                    {field: "week", name: english ? "Week" : "周次"},
                    {field: "sales", name: english ? "Sales" : "销售额"},
                ],
            },
        };
    }
    """,
    Output({"type": "g2-theme-chart", "index": "linked-detail"}, "options"),
    Input({"type": "g2-theme-chart", "index": "linked-source"}, "clickData"),
    prevent_initial_call=True,
)
'''


def function_props():
    return dac.G2(
        id={"type": "g2-theme-chart", "index": "function-props"},
        options={
            "type": "interval",
            "data": SALES_DATA,
            "encode": {"x": "category", "y": "value"},
            "tooltip": {
                "items": [
                    {
                        "field": "value",
                        "name": "销售额",
                        "valueFormatter": {
                            "function": "g2.formatCurrency",
                            "options": {"currency": "USD"},
                        },
                    }
                ]
            },
        },
        style={"height": 340},
    )


G2_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.g2 = dacfuncs.g2 || {};

dacfuncs.g2.formatCurrency = function (value, options) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: options.currency,
        maximumFractionDigits: 0,
    }).format(value);
};
"""

DEMOS = (
    DemoSpec(
        "g2-basic",
        "g2",
        "基础使用",
        "使用 G2 Spec 声明柱状图。",
        basic,
        wide=True,
    ),
    DemoSpec(
        "g2-export",
        "g2",
        "图片导出",
        "使用 export 配置启用内置按钮，直接在浏览器中生成并下载图片。",
        image_export,
        wide=True,
    ),
    DemoSpec(
        "g2-auto",
        "g2",
        "Auto 智能图表",
        "设置 type 为 auto，由 AVA 根据数据自动推荐并生成图表。",
        auto_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-openai",
        "g2",
        "OpenAI 生成图表",
        "使用内置 G2 Prompt 将自然语言需求转换为 JSON-safe G2 Spec，并在 Dash 回调中渲染图表。",
        openai_generated_chart,
        wide=True,
        python_source_by_locale=G2_OPENAI_SOURCES,
        source="dash",
    ),
    DemoSpec(
        "g2-area",
        "g2",
        "面积图",
        "使用面积和折线标记展示连续时间序列的变化趋势。",
        area_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-sankey",
        "g2",
        "桑基图",
        "使用节点和流向关系展示访问到支付的用户转化路径。",
        sankey_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-sunburst",
        "g2",
        "旭日图",
        "使用 Sunburst 展示业务分类的层级结构，并支持点击节点下钻。",
        sunburst_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-heatmap",
        "g2",
        "热力图",
        "使用单元格颜色展示一周不同时段的活跃度分布。",
        heatmap_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-radar",
        "g2",
        "雷达图",
        "在极坐标中对比两个产品的多项能力指标。",
        radar_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-scatter",
        "g2",
        "散点图",
        "使用散点展示身高、体重与分组之间的关系。",
        scatter_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-line-point",
        "g2",
        "折线 + 点",
        "叠加折线和数据点，同时展示整体趋势与每个观测值。",
        line_point_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-pie",
        "g2",
        "饼图",
        "使用极坐标和堆叠变换展示各分类占比。",
        pie_chart,
        wide=True,
    ),
    DemoSpec(
        "g2-realtime",
        "g2",
        "实时图表更新",
        "使用 Dash Patch 仅更新 options.data，在固定 X、Y 轴范围内平滑更新折线。",
        realtime_update,
        wide=True,
        python_callback=REALTIME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-events",
        "g2",
        "图表交互事件与画刷选择",
        "在同一散点图中获取点击、悬停、单点选择和画刷选择事件。",
        events,
        wide=True,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-linked",
        "g2",
        "图表联动",
        "使用 clickData 将月销售柱图联动为周销售面积图。",
        linked_charts,
        wide=True,
        python_callback=LINKED_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "g2-function-props",
        "g2",
        "Function Props",
        "在 G2 Spec 内使用 dashAntdFunctions 格式化提示内容。",
        function_props,
        wide=True,
        javascript=G2_FUNCTIONS,
        source="dash",
    ),
)
