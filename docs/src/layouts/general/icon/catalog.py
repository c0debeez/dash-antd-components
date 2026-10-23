"""Browsable catalog of the icon factories shipped with the package."""

from __future__ import annotations

from functools import lru_cache
from typing import Any, cast

from dash import html

import dash_antd_components as dac
from dash_antd_components import icons
from dash_antd_components.Icon import IconName

PAGE_SIZE = 60
STYLE_SUFFIXES = {"outlined": "Outlined", "filled": "Filled", "twotone": "TwoTone"}
CATEGORY_TITLES = (
    ("directional", "方向性图标"),
    ("suggestion", "提示建议性图标"),
    ("editing", "编辑类图标"),
    ("data", "数据类图标"),
    ("brand", "品牌和标识类图标"),
    ("general", "网站通用图标"),
)

# Keep the Ant Design catalog order within each category. Icons not listed here
# are still displayed under the website/general category.
CATEGORY_ICON_NAMES = {
    "directional": """
        StepBackwardOutlined StepBackwardFilled StepForwardOutlined StepForwardFilled
        FastBackwardOutlined FastBackwardFilled FastForwardOutlined FastForwardFilled
        ShrinkOutlined ArrowsAltOutlined DownOutlined UpOutlined LeftOutlined RightOutlined
        CaretUpOutlined CaretUpFilled CaretDownOutlined CaretDownFilled
        CaretLeftOutlined CaretLeftFilled CaretRightOutlined CaretRightFilled
        UpCircleOutlined UpCircleFilled UpCircleTwoTone
        DownCircleOutlined DownCircleFilled DownCircleTwoTone
        LeftCircleOutlined LeftCircleFilled LeftCircleTwoTone
        RightCircleOutlined RightCircleFilled RightCircleTwoTone
        DoubleRightOutlined DoubleLeftOutlined VerticalLeftOutlined VerticalRightOutlined
        VerticalAlignTopOutlined VerticalAlignMiddleOutlined VerticalAlignBottomOutlined
        ForwardOutlined ForwardFilled BackwardOutlined BackwardFilled RollbackOutlined
        EnterOutlined RetweetOutlined SwapOutlined SwapLeftOutlined SwapRightOutlined
        ArrowUpOutlined ArrowDownOutlined ArrowLeftOutlined ArrowRightOutlined
        PlayCircleOutlined PlayCircleFilled PlayCircleTwoTone
        UpSquareOutlined UpSquareFilled UpSquareTwoTone
        DownSquareOutlined DownSquareFilled DownSquareTwoTone
        LeftSquareOutlined LeftSquareFilled LeftSquareTwoTone
        RightSquareOutlined RightSquareFilled RightSquareTwoTone
        LoginOutlined LogoutOutlined MenuFoldOutlined MenuUnfoldOutlined
        BorderBottomOutlined BorderHorizontalOutlined BorderInnerOutlined BorderOuterOutlined
        BorderLeftOutlined BorderRightOutlined BorderTopOutlined BorderVerticleOutlined
        PicCenterOutlined PicLeftOutlined PicRightOutlined
        RadiusBottomleftOutlined RadiusBottomrightOutlined RadiusUpleftOutlined RadiusUprightOutlined
        FullscreenOutlined FullscreenExitOutlined
    """.split(),
    "suggestion": """
        QuestionOutlined QuestionCircleOutlined QuestionCircleFilled QuestionCircleTwoTone
        PlusOutlined PlusCircleOutlined PlusCircleFilled PlusCircleTwoTone
        PauseOutlined PauseCircleOutlined PauseCircleFilled PauseCircleTwoTone
        MinusOutlined MinusCircleOutlined MinusCircleFilled MinusCircleTwoTone
        PlusSquareOutlined PlusSquareFilled PlusSquareTwoTone
        MinusSquareOutlined MinusSquareFilled MinusSquareTwoTone
        InfoOutlined InfoCircleOutlined InfoCircleFilled InfoCircleTwoTone
        ExclamationOutlined ExclamationCircleOutlined ExclamationCircleFilled ExclamationCircleTwoTone
        CloseOutlined CloseCircleOutlined CloseCircleFilled CloseCircleTwoTone
        CloseSquareOutlined CloseSquareFilled CloseSquareTwoTone
        CheckOutlined CheckCircleOutlined CheckCircleFilled CheckCircleTwoTone
        CheckSquareOutlined CheckSquareFilled CheckSquareTwoTone
        ClockCircleOutlined ClockCircleFilled ClockCircleTwoTone
        WarningOutlined WarningFilled WarningTwoTone IssuesCloseOutlined
        StopOutlined StopFilled StopTwoTone
    """.split(),
    "editing": """
        EditOutlined EditFilled EditTwoTone FormOutlined
        CopyOutlined CopyFilled CopyTwoTone ScissorOutlined
        DeleteOutlined DeleteFilled DeleteTwoTone
        SnippetsOutlined SnippetsFilled SnippetsTwoTone
        DiffOutlined DiffFilled DiffTwoTone
        HighlightOutlined HighlightFilled HighlightTwoTone
        AlignCenterOutlined AlignLeftOutlined AlignRightOutlined BgColorsOutlined
        BoldOutlined ItalicOutlined UnderlineOutlined StrikethroughOutlined
        RedoOutlined UndoOutlined ZoomInOutlined ZoomOutOutlined
        FontColorsOutlined FontSizeOutlined LineHeightOutlined DashOutlined SmallDashOutlined
        SortAscendingOutlined SortDescendingOutlined DragOutlined
        OrderedListOutlined UnorderedListOutlined RadiusSettingOutlined
        ColumnWidthOutlined ColumnHeightOutlined
    """.split(),
    "data": """
        AreaChartOutlined PieChartOutlined PieChartFilled PieChartTwoTone
        BarChartOutlined DotChartOutlined LineChartOutlined RadarChartOutlined HeatMapOutlined
        FallOutlined RiseOutlined StockOutlined
        BoxPlotOutlined BoxPlotFilled BoxPlotTwoTone
        FundOutlined FundFilled FundTwoTone
        SlidersOutlined SlidersFilled SlidersTwoTone
    """.split(),
    "brand": """
        AndroidOutlined AndroidFilled AppleOutlined AppleFilled WindowsOutlined WindowsFilled
        IeOutlined IeCircleFilled IeSquareFilled ChromeOutlined ChromeFilled
        GithubOutlined GithubFilled AliwangwangOutlined AliwangwangFilled DingdingOutlined
        WeiboSquareOutlined WeiboSquareFilled WeiboCircleOutlined WeiboCircleFilled
        TaobaoCircleOutlined TaobaoCircleFilled Html5Outlined Html5Filled Html5TwoTone
        WeiboOutlined TwitterOutlined TwitterCircleFilled TwitterSquareFilled
        WechatOutlined WechatFilled WhatsAppOutlined YoutubeOutlined YoutubeFilled
        AlipayCircleOutlined AlipayCircleFilled TaobaoOutlined TaobaoSquareFilled
        DingtalkOutlined DingtalkCircleFilled DingtalkSquareFilled
        SkypeOutlined SkypeFilled QqOutlined QqCircleFilled QqSquareFilled
        MediumWorkmarkOutlined GitlabOutlined GitlabFilled MediumOutlined
        MediumCircleFilled MediumSquareFilled LinkedinOutlined LinkedinFilled
        GooglePlusOutlined GooglePlusCircleFilled GooglePlusSquareFilled
        DropboxOutlined DropboxCircleFilled DropboxSquareFilled
        FacebookOutlined FacebookFilled CodepenOutlined CodepenSquareFilled
        CodeSandboxOutlined CodeSandboxSquareFilled CodeSandboxCircleFilled
        AmazonOutlined AmazonCircleFilled AmazonSquareFilled
        GoogleOutlined GoogleCircleFilled GoogleSquareFilled
        CodepenCircleOutlined CodepenCircleFilled AlipayOutlined AlipaySquareFilled
        AntDesignOutlined AntCloudOutlined AliyunOutlined
        ZhihuOutlined ZhihuCircleFilled ZhihuSquareFilled
        SlackOutlined SlackCircleFilled SlackSquareOutlined SlackSquareFilled
        BehanceOutlined BehanceCircleFilled BehanceSquareOutlined BehanceSquareFilled
        DribbbleOutlined DribbbleCircleFilled DribbbleSquareOutlined DribbbleSquareFilled
        InstagramOutlined InstagramFilled YuqueOutlined YuqueFilled
        AlibabaOutlined YahooOutlined YahooFilled
        RedditOutlined RedditCircleFilled RedditSquareFilled
        SketchOutlined SketchCircleFilled SketchSquareFilled
        WechatWorkOutlined WechatWorkFilled
        OpenAIOutlined OpenAIFilled AnthropicFilled ClaudeFilled GeminiFilled
        MistralFilled DeepSeekFilled QwenFilled PerplexityFilled HuggingFaceFilled
        OllamaFilled ReplicateFilled ElevenLabsFilled TelegramFilled MastodonFilled
        ThreadsFilled SnapchatFilled DiscordOutlined DiscordFilled XOutlined XFilled
        BilibiliOutlined BilibiliFilled PinterestOutlined PinterestFilled
        TikTokOutlined TikTokFilled SpotifyOutlined SpotifyFilled
        TwitchOutlined TwitchFilled LinuxOutlined JavaOutlined JavaScriptOutlined
        PythonOutlined RubyOutlined DotNetOutlined KubernetesOutlined DockerOutlined
        BaiduOutlined HarmonyOSOutlined
    """.split(),
}


@lru_cache(maxsize=1)
def icon_catalog() -> tuple[tuple[str, str, str], ...]:
    available = set(icons.__all__)
    categorized = {name for names in CATEGORY_ICON_NAMES.values() for name in names}
    records = [
        (name, getattr(icons, name)().icon, category)
        for category, _ in CATEGORY_TITLES[:-1]
        for name in CATEGORY_ICON_NAMES[category]
        if name in available
    ]
    records.extend((name, getattr(icons, name)().icon, "general") for name in icons.__all__ if name not in categorized)
    return tuple(records)


def filtered_icons(style: str = "all", query: str = "") -> tuple[tuple[str, str, str], ...]:
    suffix = STYLE_SUFFIXES.get(style)
    normalized = (query or "").strip().casefold().replace(" ", "")
    return tuple(
        record
        for record in icon_catalog()
        if (suffix is None or record[0].endswith(suffix))
        and (not normalized or normalized in record[0].casefold() or normalized in record[1].replace("-", ""))
    )


def catalog_grid(records: tuple[tuple[str, str, str], ...]):
    if not records:
        return dac.Empty(description="没有匹配的图标", image="simple", className="py-12")

    groups = []
    for category, title in CATEGORY_TITLES:
        entries = [record for record in records if record[2] == category]
        if not entries:
            continue
        groups.append(
            html.Section(
                [
                    dac.Title(title, level=5, className="mb-4!"),
                    html.Div(
                        [
                            html.Button(
                                [
                                    dac.Icon(icon=cast(IconName, key), style={"fontSize": 28}, ariaLabel=name),
                                    html.Span(name, className="block w-full truncate text-xs"),
                                ],
                                id={"type": "icon-catalog-copy", "index": name},
                                type="button",
                                title=f"{name}()",
                                **cast(dict[str, Any], {"aria-label": f"Copy {name}"}),
                                className=(
                                    "flex min-w-0 cursor-pointer flex-col items-center gap-3 rounded-md border-0 bg-transparent "
                                    "px-1 py-4 text-center text-slate-700 transition-colors "
                                    "hover:bg-slate-100 hover:text-blue-600 focus-visible:outline-2 "
                                    "focus-visible:outline-blue-500 dark:text-slate-300 "
                                    "dark:hover:bg-[#1b2940] dark:hover:text-blue-400"
                                ),
                            )
                            for name, key, _ in entries
                        ],
                        className="grid grid-cols-3 gap-1 sm:grid-cols-4 md:grid-cols-6 2xl:grid-cols-8",
                    ),
                ],
                className="mb-7",
            )
        )
    return html.Div(groups)
