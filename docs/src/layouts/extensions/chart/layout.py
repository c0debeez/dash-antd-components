from __future__ import annotations

import math
from typing import Any, cast

from dash import dcc, html

import dash_antd_components as dac
from dash_antd_components.Chart import ChartSpecType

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
    "regional-ranking": {
        "zh-cn": {
            "label": "区域销售排名",
            "prompt": "请比较华东、华南、华北、西南、华中和东北六个区域本季度的销售额，分别为 286、241、198、176、153 和 119 万元。按销售额从高到低排列，用横向条形展示，条形末端直接标出金额，前三名使用更醒目的颜色。鼠标移到条形上时显示区域、销售额和排名。",  # noqa: E501
        },
        "en-us": {
            "label": "Regional sales ranking",
            "prompt": "Compare quarterly sales across East, South, North, Southwest, Central, and Northeast regions: 2.86, 2.41, 1.98, 1.76, 1.53, and 1.19 million CNY. Sort from highest to lowest and use horizontal bars, placing the amount at the end of each bar and emphasizing the top three. Show the region, sales amount, and rank when someone points at a bar.",  # noqa: E501
        },
    },
    "conversion-flow": {
        "zh-cn": {
            "label": "用户转化流向",
            "prompt": "请分析一次电商活动的用户转化流向。共有 12000 人访问首页，其中 7600 人浏览商品、2700 人直接离开、1700 人进入搜索；浏览商品后有 4100 人加入购物车、2100 人离开、1400 人直接下单；搜索后有 900 人浏览商品、500 人离开、300 人直接下单；最终加入购物车的用户中 3200 人提交订单，直接下单共 1500 人，成功支付分别为 2750 人和 1280 人。请用桑基图展示各阶段之间的流向和人数，重点突出最终支付路径，指向每条流向时显示起点、终点和人数。",  # noqa: E501
        },
        "en-us": {
            "label": "User conversion flow",
            "prompt": "Analyze an ecommerce campaign flow. Of 12,000 homepage visitors, 7,600 viewed products, 2,700 left, and 1,700 searched. After viewing products, 4,100 added to cart, 2,100 left, and 1,400 ordered directly. From search, 900 viewed products, 500 left, and 300 ordered directly. Then 3,200 cart users submitted an order; direct orders totaled 1,500; successful payments were 2,750 and 1,280 respectively. Use a Sankey diagram to show people moving between stages, emphasize paths ending in payment, and show source, destination, and count when someone points at a flow.",  # noqa: E501
        },
    },
    "product-radar": {
        "zh-cn": {
            "label": "产品能力对比",
            "prompt": "请比较产品 A 和产品 B 的六项能力评分。产品 A 的易用性、性能、稳定性、功能完整度、服务和性价比分别为 88、76、91、82、79、85；产品 B 分别为 74、90、83、92、86、72，满分 100。请用雷达图叠加两款产品的轮廓和半透明区域，让优势差异容易比较，并在指向数据时显示产品、能力名称和分数。",  # noqa: E501
        },
        "en-us": {
            "label": "Product capability comparison",
            "prompt": "Compare Product A and Product B across six capabilities. Product A scores 88, 76, 91, 82, 79, and 85 for usability, performance, reliability, feature completeness, service, and value; Product B scores 74, 90, 83, 92, 86, and 72. The maximum is 100. Use a radar chart with outlined, translucent areas so differences are easy to compare, and show product, capability, and score when someone points at the data.",  # noqa: E501
        },
    },
    "portfolio-treemap": {
        "zh-cn": {
            "label": "产品组合矩形树图",
            "prompt": "请展示公司产品组合的年度收入结构。企业软件下包含协作平台 860 万、数据平台 640 万和安全产品 420 万；云服务下包含计算服务 780 万、存储服务 510 万和数据库 590 万；专业服务下包含实施 360 万和咨询 290 万。请用矩形树图表现两级分类，面积代表收入大小，同一业务线使用相近颜色，每个区域显示产品名称和收入，指向区域时同时显示所属业务线。",  # noqa: E501
        },
        "en-us": {
            "label": "Product portfolio treemap",
            "prompt": "Show annual revenue across a product portfolio. Enterprise Software contains Collaboration 8.6 million, Data Platform 6.4 million, and Security 4.2 million CNY; Cloud Services contains Compute 7.8 million, Storage 5.1 million, and Database 5.9 million; Professional Services contains Implementation 3.6 million and Consulting 2.9 million. Use a two-level treemap where area represents revenue, products in one business line use related colors, each region shows product and revenue, and pointing at it also shows its business line.",  # noqa: E501
        },
    },
    "delivery-boxplot": {
        "zh-cn": {
            "label": "配送时长分布",
            "prompt": "请比较四个配送中心最近一周订单的配送时长分布，单位为小时。东区样本为 18、20、21、22、23、24、25、27、31；南区为 16、18、19、19、20、21、22、24、29；西区为 21、23、24、26、27、29、31、34、38；北区为 17、19、20、22、22、23、25、26、35。请用箱线图展示中位数、主要分布范围和异常值，让四个中心便于横向比较，指向图形时显示中心名称和统计结果。",  # noqa: E501
        },
        "en-us": {
            "label": "Delivery-time distribution",
            "prompt": "Compare delivery-time distributions for four fulfillment centers over the past week, in hours. East samples: 18, 20, 21, 22, 23, 24, 25, 27, 31; South: 16, 18, 19, 19, 20, 21, 22, 24, 29; West: 21, 23, 24, 26, 27, 29, 31, 34, 38; North: 17, 19, 20, 22, 22, 23, 25, 26, 35. Use box plots to show medians, main ranges, and outliers for easy comparison, and show the center and statistics when someone points at a plot.",  # noqa: E501
        },
    },
    "traffic-composition": {
        "zh-cn": {
            "label": "流量来源占比趋势",
            "prompt": "请比较网站最近四个季度的流量来源占比。第一季度自然搜索 42%、付费广告 28%、直接访问 18%、社交媒体 12%；第二季度为 39%、31%、17%、13%；第三季度为 36%、34%、16%、14%；第四季度为 38%、30%、17%、15%。请用每个季度合计为 100% 的堆叠面积图展示来源结构变化，不同来源用不同颜色，并在指向区域时显示季度、来源和占比。",  # noqa: E501
        },
        "en-us": {
            "label": "Traffic source mix trend",
            "prompt": "Compare website traffic-source share over four quarters. Q1: organic search 42%, paid ads 28%, direct 18%, social 12%; Q2: 39%, 31%, 17%, 13%; Q3: 36%, 34%, 16%, 14%; Q4: 38%, 30%, 17%, 15%. Use a 100% stacked area chart to show how the mix changes, assign a different color to each source, and show quarter, source, and share when someone points at an area.",  # noqa: E501
        },
    },
}
OPENAI_CHART_PROMPT = OPENAI_PROMPT_SCENARIOS["revenue-target"]["zh-cn"]["prompt"]
OPENAI_CHART_PROMPT_EN = OPENAI_PROMPT_SCENARIOS["revenue-target"]["en-us"]["prompt"]
OPENAI_FORMAT_HINT = "选择场景并生成预录制图表；演示不会请求 LLM。查看示例代码可了解真实接入方式。"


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
    {"item": "分类一", "share": 0.4},
    {"item": "分类二", "share": 0.21},
    {"item": "分类三", "share": 0.17},
    {"item": "分类四", "share": 0.13},
    {"item": "分类五", "share": 0.09},
]

PIE_COLORS = ["#5B8FF9", "#5AD8A6", "#F6BD16", "#E8684A", "#6DC8EC"]

GANTT_DATA = [
    {"task": "需求分析", "phase": "规划", "start": 1, "end": 4},
    {"task": "界面设计", "phase": "规划", "start": 3, "end": 7},
    {"task": "前端开发", "phase": "开发", "start": 6, "end": 13},
    {"task": "后端开发", "phase": "开发", "start": 5, "end": 14},
    {"task": "测试验收", "phase": "验收", "start": 13, "end": 17},
]

COMPARISON_DATA = [
    {"month": month, "product": product, "sales": sales}
    for month, first, second in (("一月", 42, 31), ("二月", 48, 35), ("三月", 55, 39), ("四月", 61, 44))
    for product, sales in (("产品 A", first), ("产品 B", second))
]

HISTOGRAM_DATA = [
    {"start": start, "end": start + 10, "count": count}
    for start, count in ((0, 4), (10, 12), (20, 27), (30, 38), (40, 29), (50, 16), (60, 7))
]

BOX_DATA = [
    {"product": "产品 A", "min": 18, "q1": 27, "median": 34, "q3": 42, "max": 53, "stats": [18, 27, 34, 42, 53]},
    {"product": "产品 B", "min": 22, "q1": 32, "median": 39, "q3": 47, "max": 58, "stats": [22, 32, 39, 47, 58]},
    {"product": "产品 C", "min": 14, "q1": 24, "median": 31, "q3": 40, "max": 49, "stats": [14, 24, 31, 40, 49]},
]

TREEMAP_DATA = {
    "name": "产品组合",
    "children": [
        {"name": "软件", "children": [{"name": "产品 A", "value": 86}, {"name": "产品 B", "value": 64}]},
        {"name": "服务", "children": [{"name": "产品 C", "value": 72}, {"name": "产品 D", "value": 49}]},
    ],
}

FUNNEL_DATA = [
    {"stage": "访问", "users": 1200, "rate": "100%"},
    {"stage": "浏览", "users": 860, "rate": "71.7%"},
    {"stage": "加购", "users": 490, "rate": "40.8%"},
    {"stage": "下单", "users": 310, "rate": "25.8%"},
    {"stage": "支付", "users": 245, "rate": "20.4%"},
]

BULLET_DATA = [
    {"metric": "产品 A", "maximum": 100, "actual": 74, "target": 80},
    {"metric": "产品 B", "maximum": 100, "actual": 91, "target": 85},
    {"metric": "产品 C", "maximum": 100, "actual": 63, "target": 75},
]

BUBBLE_DATA = [
    {"product": "产品 A", "input": 32, "output": 55, "users": 18, "group": "软件"},
    {"product": "产品 B", "input": 45, "output": 72, "users": 26, "group": "软件"},
    {"product": "产品 C", "input": 58, "output": 66, "users": 34, "group": "服务"},
    {"product": "产品 D", "input": 67, "output": 87, "users": 42, "group": "服务"},
    {"product": "产品 E", "input": 76, "output": 79, "users": 31, "group": "软件"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "basic"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "auto"},
        options={"type": "auto", "data": AUTO_DATA},
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


CHART_LLM_URL = "/api/chart/generate"
CHART_LLM_ERROR_EVENT = "llm-error"
CHART_LLM_START_JS = """function (nClicks, prompt) {
    if (!nClicks) return [dash_clientside.no_update, dash_clientside.no_update, dash_clientside.no_update];
    return [{prompt: String(prompt || "")}, "open", null];
}"""
CHART_LLM_LOADING_JS = """function (status, message) {
    if (message && message.event === "llm-error") return false;
    return status === "CONNECTING" || status === "CONNECTED";
}"""


def openai_generated_chart():
    return dac.Flex(
        [
            dac.Select(
                id="chart-openai-scenario",
                value="revenue-target",
                options=[
                    {"label": scenario["zh-cn"]["label"], "value": key} for key, scenario in OPENAI_PROMPT_SCENARIOS.items()
                ],
                showSearch={"optionFilterProp": "label"},
                style={"width": 280},
            ),
            dac.TextAreaInput(
                id="chart-openai-prompt",
                value=OPENAI_CHART_PROMPT,
                placeholder="选择预设图表场景",
                autoSize={"minRows": 3, "maxRows": 6},
                maxLength=4000,
                readOnly=True,
                showCount=True,
            ),
            dac.Text(OPENAI_FORMAT_HINT, id="chart-openai-hint", type="secondary"),
            dac.Flex(
                [
                    dac.Button(
                        "生成图表",
                        id="chart-openai-generate",
                        type="primary",
                        icon=dac.Icon(icon="open-ai-outlined"),
                    ),
                    dac.Button(
                        "查看代码",
                        id="chart-openai-view-code",
                        icon=dac.Icon(icon="code-outlined"),
                        disabled=True,
                    ),
                    dac.Fragment(id="chart-openai-message"),
                ],
                align="center",
                gap="small",
                wrap=True,
            ),
            html.Div(
                dac.Empty(image="simple", className="p-12"),
                id="chart-openai-result",
            ),
            dcc.Store(id="chart-openai-code", storage_type="memory"),
            dac.Modal(
                dac.Highlight(
                    id="chart-openai-code-highlight",
                    code="",
                    language="python",
                    copyable=True,
                    showLineNumbers=True,
                    theme="system",
                    style={"height": "60vh", "margin": 0, "overflow": "auto"},
                ),
                id="chart-openai-code-modal",
                title="当前 Chart 图表代码",
                open=False,
                footer=None,
                width=800,
            ),
            dac.EventSource(
                id="chart-openai-source",
                url=CHART_LLM_URL,
                method="POST",
                body={"prompt": OPENAI_CHART_PROMPT},
                events=[CHART_LLM_ERROR_EVENT],
                immediate=False,
                autoReconnect=False,
                style={"display": "none"},
            ),
        ],
        vertical=True,
        gap="middle",
    )


def openai_example_source(prompt, generate_label, empty_text, success_text, invalid_text):
    return f'''from collections.abc import AsyncIterator
import json
from os import getenv

from dash import Input, Output, State, html, no_update
from fastapi.responses import StreamingResponse
from openai import AsyncOpenAI
from pydantic import BaseModel

import dash_antd_components as dac
from dash_antd_components.prompts.chart import system_prompt
from dash_antd_components.validators.chart import validate_options

PROMPT = {prompt!r}
client = AsyncOpenAI()


class GenerateRequest(BaseModel):
    prompt: str


layout = dac.Flex(
    [
        dac.EventSource(
            id="chart-openai-source",
            url="/chart-openai-sse",
            method="POST",
            body={{"prompt": PROMPT}},
            events=["llm-error"],
            immediate=False,
            autoReconnect=False,
        ),
        dac.TextAreaInput(
            id="chart-openai-prompt",
            value=PROMPT,
            autoSize={{"minRows": 3, "maxRows": 6}},
        ),
        dac.Button({generate_label!r}, id="chart-openai-generate", type="primary"),
        dac.Fragment(id="chart-openai-message"),
        html.Div({empty_text!r}, id="chart-openai-result"),
    ],
    vertical=True,
    gap="middle",
)


app.clientside_callback(
    r"""{CHART_LLM_START_JS}""",
    Output("chart-openai-source", "body"),
    Output("chart-openai-source", "operation"),
    Output("chart-openai-source", "message"),
    Input("chart-openai-generate", "n_clicks"),
    State("chart-openai-prompt", "value"),
    prevent_initial_call=True,
)

app.clientside_callback(
    r"""{CHART_LLM_LOADING_JS}""",
    Output("chart-openai-generate", "loading"),
    Input("chart-openai-source", "status"),
    Input("chart-openai-source", "message"),
)


@app.callback(
    Output("chart-openai-result", "children"),
    Output("chart-openai-message", "children"),
    Input("chart-openai-source", "message"),
    prevent_initial_call=True,
)
def render_openai_chart(message):
    if not isinstance(message, dict) or message.get("event") != "message":
        return no_update, no_update
    options = json.loads(message["data"])

    return (
        dac.Chart(
            options=options,
            export={{"format": "png", "filename": "chart-openai-chart"}},
            responsive=True,
            style={{"height": "500px", "width": "100%", "minWidth": 0}},
        ),
        dac.Message({success_text!r}, type="success"),
    )


@app.callback(Input("chart-openai-source", "message"), prevent_initial_call=True)
def on_error(message):
    if isinstance(message, dict) and message.get("event") == "llm-error":
        raise RuntimeError(message.get("data") or {invalid_text!r})


@app.server.post("/chart-openai-sse")
async def chart_openai_sse(payload: GenerateRequest):
    async def generate() -> AsyncIterator[str]:
        try:
            completion = await client.chat.completions.create(
                model=getenv("OPENAI_MODEL", "gpt-5-mini"),
                messages=[
                    {{"role": "system", "content": system_prompt}},
                    {{"role": "user", "content": payload.prompt}},
                ],
                response_format={{"type": "json_object"}},
            )
            choice = completion.choices[0]
            if choice.message.refusal or choice.finish_reason != "stop":
                raise ValueError({invalid_text!r})
            options = json.loads(choice.message.content or "{{}}")
            errors = validate_options(options)
            if errors:
                raise ValueError({invalid_text!r})
            yield f"data: {{json.dumps(options, ensure_ascii=False)}}\\n\\n"
        except Exception as error:
            detail = " ".join(str(error).split()) or error.__class__.__name__
            yield f"event: llm-error\\ndata: {{detail}}\\n\\n"

    return StreamingResponse(generate(), media_type="text/event-stream")
'''


CHART_OPENAI_SOURCES = {
    "zh-cn": openai_example_source(
        OPENAI_CHART_PROMPT,
        "生成图表",
        "输入图表需求后生成 Chart 图表",
        "Chart 图表已生成",
        "生成结果未通过校验，请调整需求后重试。",
    ),
    "en-us": openai_example_source(
        OPENAI_CHART_PROMPT_EN,
        "Generate with OpenAI",
        "Enter a chart requirement to generate a Chart",
        "Chart generated",
        "The generated chart failed validation. Adjust your request and try again.",
    ),
}


def area_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "area"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "sankey"},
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
            "tooltip": {
                "nodeItems": [{"field": "value", "name": "数值"}],
                "linkTitle": False,
                "linkItems": [
                    {"field": "source", "name": "来源"},
                    {"field": "target", "name": "目标"},
                    {"field": "value", "name": "数值"},
                ],
            },
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def sunburst_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "sunburst"},
        options={
            "type": "sunburst",
            "data": {"value": SUNBURST_DATA},
            "encode": {"value": "sum"},
            "coordinate": {"type": "polar", "outerRadius": 0.88},
            "legend": {"color": {"position": "top", "title": False, "crossPadding": 32}},
            "animate": {"enter": {"type": "waveIn"}},
            "interaction": {
                "drillDown": {
                    "breadCrumb": {"rootText": "root"},
                    "isFixedColor": True,
                }
            },
            "tooltip": {
                "title": "path",
                "items": [{"field": "sum", "name": "数值"}],
            },
        },
        responsive=True,
        style={"height": 440, "width": "100%"},
    )


def heatmap_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "heatmap"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "radar"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "scatter"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "line-point"},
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
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "pie"},
        options={
            "type": "interval",
            "data": PIE_DATA,
            "coordinate": {"type": "theta", "outerRadius": 0.8},
            "transform": [{"type": "stackY"}],
            "encode": {"y": "share", "color": "item"},
            "scale": {"color": {"range": PIE_COLORS}},
            "legend": {"color": {"position": "bottom", "layout": {"justifyContent": "center"}}},
            "labels": [{"text": "item", "position": "outside"}],
            "tooltip": {
                "title": False,
                "items": [
                    {"field": "item", "name": "分类"},
                    {"field": "share", "name": "占比", "valueFormatter": ".0%"},
                ],
            },
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def gantt_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "gantt"},
        options={
            "type": "interval",
            "data": GANTT_DATA,
            "encode": {"x": "task", "y": "start", "y1": "end", "color": "phase"},
            "coordinate": {"transform": [{"type": "transpose"}]},
            "axis": {"x": {"title": "任务"}, "y": {"title": "天数"}},
            "legend": {"color": {"title": "阶段"}},
            "tooltip": tooltip_items(
                ("task", "任务"),
                ("phase", "阶段"),
                ("start", "开始（天）"),
                ("end", "结束（天）"),
            ),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def grouped_column_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "grouped-column"},
        options={
            "type": "interval",
            "data": COMPARISON_DATA,
            "encode": {"x": "month", "y": "sales", "color": "product"},
            "transform": [{"type": "dodgeX"}],
            "axis": {"x": {"title": "月份"}, "y": {"title": "销售额（万元）"}},
            "legend": {"color": {"title": "产品"}},
            "tooltip": tooltip_items(("month", "月份"), ("product", "产品"), ("sales", "销售额（万元）")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def stacked_column_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "stacked-column"},
        options={
            "type": "interval",
            "data": COMPARISON_DATA,
            "encode": {"x": "month", "y": "sales", "color": "product"},
            "transform": [{"type": "stackY"}],
            "axis": {"x": {"title": "月份"}, "y": {"title": "销售额（万元）"}},
            "legend": {"color": {"title": "产品"}},
            "tooltip": tooltip_items(("month", "月份"), ("product", "产品"), ("sales", "销售额（万元）")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def histogram_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "histogram"},
        options={
            "type": "rect",
            "data": HISTOGRAM_DATA,
            "encode": {"x": "start", "x1": "end", "y": "count"},
            "axis": {"x": {"title": "配送时长（分钟）"}, "y": {"title": "订单数"}},
            "tooltip": tooltip_items(("start", "区间起点"), ("end", "区间终点"), ("count", "订单数")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def box_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "box"},
        options={
            "type": "box",
            "data": BOX_DATA,
            "encode": {"x": "product", "y": "stats", "color": "product"},
            "axis": {"x": {"title": "产品"}, "y": {"title": "响应时间（分钟）"}},
            "legend": {"color": {"title": "产品"}},
            "tooltip": tooltip_items(
                ("product", "产品"),
                ("min", "最小值"),
                ("q1", "下四分位数"),
                ("median", "中位数"),
                ("q3", "上四分位数"),
                ("max", "最大值"),
            ),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def treemap_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "treemap"},
        options={
            "type": "treemap",
            "data": {"value": TREEMAP_DATA},
            "layout": {"tile": "treemapSquarify", "paddingInner": 3},
            "encode": {"value": "value"},
            "scale": {"color": {"range": ["#1765c1", "#087f6b"]}},
            "legend": False,
            "style": {"labelFontSize": 12, "labelFill": "#fff"},
            "tooltip": {"title": False, "items": [{"field": "value", "name": "营收（万元）"}]},
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def funnel_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "funnel"},
        options={
            "type": "interval",
            "data": FUNNEL_DATA,
            "encode": {"x": "stage", "y": "users", "color": "stage", "shape": "funnel"},
            "transform": [{"type": "symmetryY"}],
            "coordinate": {"transform": [{"type": "transpose"}]},
            "scale": {"x": {"padding": 0}},
            "axis": False,
            "legend": {"color": {"title": "阶段"}},
            "tooltip": tooltip_items(("stage", "阶段"), ("users", "用户数"), ("rate", "转化率")),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def bullet_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "bullet"},
        options={
            "type": "view",
            "data": BULLET_DATA,
            "coordinate": {"transform": [{"type": "transpose"}]},
            "axis": {"x": {"title": "产品"}, "y": {"title": "完成率（%）"}},
            "legend": False,
            "children": [
                {
                    "type": "interval",
                    "encode": {"x": "metric", "y": "maximum"},
                    "style": {"fill": "#8c8c8c", "fillOpacity": 0.22, "maxWidth": 34},
                    "tooltip": False,
                },
                {
                    "type": "interval",
                    "encode": {"x": "metric", "y": "actual", "color": "metric"},
                    "style": {"maxWidth": 16},
                    "tooltip": tooltip_items(("metric", "产品"), ("actual", "实际值"), ("target", "目标值")),
                },
                {
                    "type": "point",
                    "encode": {"x": "metric", "y": "target"},
                    "style": {"size": 8, "lineWidth": 2},
                    "tooltip": False,
                },
            ],
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def bubble_chart():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "bubble"},
        options={
            "type": "point",
            "data": BUBBLE_DATA,
            "encode": {"x": "input", "y": "output", "size": "users", "color": "group", "shape": "point"},
            "scale": {
                "x": {"domain": [20, 90]},
                "y": {"domain": [45, 100]},
                "size": {"range": [10, 28]},
            },
            "style": {"fillOpacity": 0.7},
            "axis": {"x": {"title": "投入（万元）"}, "y": {"title": "产出（万元）"}},
            "legend": {"color": {"title": "业务类型"}, "size": False},
            "tooltip": tooltip_items(
                ("product", "产品"),
                ("group", "业务类型"),
                ("input", "投入（万元）"),
                ("output", "产出（万元）"),
                ("users", "用户数"),
            ),
        },
        responsive=True,
        style={"height": 400, "width": "100%"},
    )


def realtime_update():
    return dac.Flex(
        [
            dac.Chart(
                id={"type": "chart-theme-chart", "index": "realtime"},
                options=realtime_options(0),
                responsive=True,
                style={"height": 320},
            ),
            dcc.Interval(id="chart-realtime-timer", interval=1000),
        ],
        vertical=True,
        gap="medium",
    )


def realtime_data(n_intervals):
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


def realtime_options(n_intervals) -> ChartSpecType:
    return {
        "type": "line",
        "data": realtime_data(n_intervals),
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
    Output({"type": "chart-theme-chart", "index": "realtime"}, "options"),
    Input("chart-realtime-timer", "n_intervals"),
)
def update_realtime_chart(n_intervals):
    patched_options = Patch()
    patched_options["data"] = _realtime_data(n_intervals)
    return patched_options
"""


def events():
    return dac.Flex(
        [
            dac.Chart(
                id={"type": "chart-theme-chart", "index": "events"},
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
                events={
                    "element:click": True,
                    "element:pointerover": {"throttle": 80},
                    "element:pointerout": True,
                    "element:select": True,
                    "element:unselect": True,
                    "brush:end": {"maxItems": 200},
                    "brush:remove": True,
                },
                style={"height": 360},
            ),
            dac.Collapse(
                items=[
                    {
                        "key": "callback-output",
                        "label": "回调输出",
                        "forceRender": True,
                        "children": html.Div(
                            dac.Highlight(
                                "点击、悬停或拖拽选择数据点",
                                id="chart-events-output",
                                language="json",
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
    Output("chart-events-output", "code"),
    Input({"type": "chart-theme-chart", "index": "events"}, "eventData"),
    Input({"type": "chart-theme-chart", "index": "events"}, "selectionState"),
    Input({"type": "chart-theme-chart", "index": "events"}, "viewState"),
)
def show_chart_events(event_data, selection_state, view_state):
    return json.dumps(
        {
            "eventData": event_data,
            "selectionState": selection_state,
            "viewState": view_state,
        },
        ensure_ascii=False,
        indent=2,
    )
"""


def linked_detail_options(datum=None) -> ChartSpecType:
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
            dac.Chart(
                id={"type": "chart-theme-chart", "index": "linked-source"},
                options={
                    "type": "interval",
                    "data": LINKED_DATA,
                    "encode": {"x": "category", "y": "sales", "color": "category"},
                    "scale": {"y": {"domainMin": 0}},
                    "axis": {"y": {"title": "月销售额"}},
                    "interaction": {"elementSelect": {"single": True}},
                    "tooltip": tooltip_items(("category", "月份"), ("sales", "月销售额")),
                },
                events=["element:click"],
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
            dac.Chart(
                id={"type": "chart-theme-chart", "index": "linked-detail"},
                options=linked_detail_options(LINKED_DATA[0]),
                style={"height": 320, "flex": "1 1 360px", "minWidth": 0},
            ),
        ],
        gap="large",
        wrap=True,
    )


LINKED_CALLBACK = '''app.clientside_callback(
    """
    function (eventData) {
        const datum = eventData && eventData.detail && eventData.detail.datum;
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
    Output({"type": "chart-theme-chart", "index": "linked-detail"}, "options"),
    Input({"type": "chart-theme-chart", "index": "linked-source"}, "eventData"),
    prevent_initial_call=True,
)
'''


def function_props():
    return dac.Chart(
        id={"type": "chart-theme-chart", "index": "function-props"},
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
                            "function": "chart.formatCurrency",
                            "options": {"currency": "USD"},
                        },
                    }
                ]
            },
        },
        style={"height": 340},
    )


CHART_FUNCTIONS = """var dacfuncs = window.dashAntdFunctions = window.dashAntdFunctions || {};
dacfuncs.chart = dacfuncs.chart || {};

dacfuncs.chart.formatCurrency = function (value, options) {
    return new Intl.NumberFormat("en-US", {
        style: "currency",
        currency: options.currency,
        maximumFractionDigits: 0,
    }).format(value);
};
"""

CHART_EXAMPLES = {
    "radar": ("雷达图", radar_chart),
    "scatter": ("散点图", scatter_chart),
    "line-point": ("折线 + 点", line_point_chart),
    "pie": ("饼图", pie_chart),
    "area": ("面积图", area_chart),
    "sankey": ("桑基图", sankey_chart),
    "sunburst": ("旭日图", sunburst_chart),
    "heatmap": ("热力图", heatmap_chart),
    "gantt": ("甘特图", gantt_chart),
    "grouped-column": ("分组柱状图", grouped_column_chart),
    "stacked-column": ("堆叠柱状图", stacked_column_chart),
    "histogram": ("直方图", histogram_chart),
    "box": ("箱形图", box_chart),
    "treemap": ("矩形树图", treemap_chart),
    "funnel": ("漏斗图", funnel_chart),
    "bullet": ("子弹图", bullet_chart),
    "bubble": ("气泡图", bubble_chart),
}


def selected_chart(chart_type):
    _, factory = CHART_EXAMPLES.get(chart_type, CHART_EXAMPLES["radar"])
    chart = factory()
    cast(Any, chart).style = {"height": 440, "width": "100%"}
    return chart


def chart_gallery():
    return dac.Flex(
        [
            dac.Select(
                id="chart-chart-type",
                value="radar",
                options=[{"label": label, "value": key} for key, (label, _) in CHART_EXAMPLES.items()],
                showSearch=True,
                style={"width": "min(100%, 280px)"},
            ),
            html.Div(selected_chart("radar"), id="chart-chart-result", style={"minWidth": 0, "height": 440}),
        ],
        vertical=True,
        gap="middle",
    )


GALLERY_CALLBACK = """@app.callback(
    Output("chart-chart-result", "children"),
    Input("chart-chart-type", "value"),
    prevent_initial_call=True,
)
def switch_chart(chart_type):
    return selected_chart(chart_type)
"""


DEMOS = (
    DemoSpec(
        "chart-basic",
        "chart",
        "基础使用",
        "使用 Chart 的 AntV G2 规范声明柱状图，并通过内置导出按钮下载图片。",
        basic,
        wide=True,
    ),
    DemoSpec(
        "chart-gallery",
        "chart",
        "图表类型",
        "切换图表类型，在同一容器中查看不同图形与交互。",
        chart_gallery,
        wide=True,
        python_callback=GALLERY_CALLBACK,
    ),
    DemoSpec(
        "chart-auto",
        "chart",
        "Auto 智能图表",
        "设置 type 为 auto，由 AVA 根据数据自动推荐并生成图表。",
        auto_chart,
        wide=True,
    ),
    DemoSpec(
        "chart-openai",
        "chart",
        "LLM 生成图表",
        "使用预录制的 LLM 结果演示将自然语言需求转换为 JSON-safe 的 AntV G2 规范；查看示例代码展示真实接入方式。",
        openai_generated_chart,
        wide=True,
        python_source_by_locale=CHART_OPENAI_SOURCES,
        source="dash",
    ),
    DemoSpec(
        "chart-realtime",
        "chart",
        "实时图表更新",
        "使用 Dash Patch 仅更新 options.data，在固定 X、Y 轴范围内平滑更新折线。",
        realtime_update,
        wide=True,
        python_callback=REALTIME_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-events",
        "chart",
        "图表交互事件与画刷选择",
        "在同一散点图中获取点击、悬停、单点选择和画刷选择事件。",
        events,
        wide=True,
        python_callback=EVENT_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-linked",
        "chart",
        "图表联动",
        "订阅 element:click，并使用统一的 eventData 信封联动周销售面积图。",
        linked_charts,
        wide=True,
        python_callback=LINKED_CALLBACK,
        source="dash",
    ),
    DemoSpec(
        "chart-function-props",
        "chart",
        "Function Props",
        "在 Chart 的 AntV G2 规范内使用 dashAntdFunctions 格式化提示内容。",
        function_props,
        wide=True,
        javascript=CHART_FUNCTIONS,
        source="dash",
    ),
)
