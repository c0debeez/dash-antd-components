"""Localized scenario descriptions shared by prerecorded examples and offline tools."""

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

INFOGRAPHIC_LLM_PROMPT = "请生成一张‘客户增长引擎’信息图，用横向箭头流程展示八个增长环节：线索获取 18.6（渠道投放与内容获客）、转化提效 12.4（线索评分与自动跟进）、复购提升 9.8（会员体系与权益运营）、口碑传播 6.2（社群激励与推荐裂变）、客户成功 7.1（培训支持与使用激活）、产品增长 10.2（试用转化与功能引导）、数据洞察 8.5（关键指标与归因分析）、生态合作 5.4（联合营销与资源互换）。每个环节使用语义匹配的图标，并用箭头体现连续增长路径。"  # noqa: E501

INFOGRAPHIC_LLM_PROMPT_EN = (
    "Create a Customer Growth Engine infographic as a horizontal arrow flow with eight stages: "
    "Lead Acquisition 18.6 (advertising and content acquisition), Conversion Efficiency 12.4 "
    "(lead scoring and automated follow-up), Repeat Purchases 9.8 (membership and benefit operations), "
    "Word of Mouth 6.2 (community incentives and referral growth), Customer Success 7.1 "
    "(training, support, and activation), Product-led Growth 10.2 (trial conversion and feature guidance), "
    "Data Insights 8.5 (key metrics and attribution analysis), and Ecosystem Partnerships 5.4 "
    "(joint marketing and resource exchange). Use a semantically matching icon for every stage and arrows "
    "to communicate a continuous growth path."
)
