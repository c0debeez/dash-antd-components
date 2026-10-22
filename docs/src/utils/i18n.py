"""Explicit-locale gettext services for the Dash documentation application."""

from __future__ import annotations

import copy
import json
from functools import lru_cache
from typing import TypeVar, cast

from babel.messages.mofile import read_mo
from babel.support import NullTranslations, Translations
from dash.development.base_component import Component

from ..config import API_PATH, LOCALE_PATH, SEMANTIC_DOM_PATH
from ..metadata import PERSISTED_PROPS_BY_COMPONENT, component_api_metadata
from .content_translation import ContentTranslator

DEFAULT_LOCALE = "zh-cn"
ENGLISH_LOCALE = "en-us"
DOMAIN = "docs"
SEMANTIC_DOM = json.loads(SEMANTIC_DOM_PATH.read_text(encoding="utf-8"))
T = TypeVar("T")
LOCALE_NAMES = {
    DEFAULT_LOCALE: "zh_CN",
    ENGLISH_LOCALE: "en_US",
}

PERSISTENCE_API_TRANSLATIONS = {
    "zh-cn": {
        "persistence": "是否启用用户交互状态持久化。",
        "persisted_props": "需要持久化的受控属性列表，例如 value、checked 或 activeKey。",
        "persistence_type": "持久化存储类型：local、session 或 memory，默认为 local。",
    },
    "en-us": {
        "persistence": "Whether to enable persistence for user-controlled state.",
        "persisted_props": "Controlled properties to persist, such as value, checked, or activeKey.",
        "persistence_type": "Persistence storage type: local, session, or memory. Defaults to local.",
    },
}

IMG_CROP_API_TRANSLATIONS = {
    "children": "用于选择并上传图片的 Upload 子组件",
    "quality": "裁切图片质量，取值范围为 0 到 1",
    "fillColor": "裁切图片小于画布时使用的填充颜色",
    "zoomSlider": "是否显示缩放滑杆",
    "rotationSlider": "是否显示旋转滑杆",
    "aspectSlider": "是否显示裁切比例滑杆",
    "showReset": "是否显示缩放、旋转和裁切比例的重置按钮",
    "resetText": "重置按钮文字",
    "aspect": "裁切区域宽高比，按宽度除以高度计算",
    "minZoom": "最小缩放倍数",
    "maxZoom": "最大缩放倍数",
    "minAspect": "最小裁切宽高比",
    "maxAspect": "最大裁切宽高比",
    "cropShape": "裁切区域形状",
    "showGrid": "是否在裁切区域显示九宫格辅助线",
    "cropperProps": "传递给 react-easy-crop 的额外 JSON 配置，不能覆盖受控属性",
    "modalClassName": "裁切弹窗类名",
    "modalTitle": "裁切弹窗标题",
    "modalWidth": "裁切弹窗宽度",
    "modalOk": "裁切弹窗确认按钮文字",
    "modalCancel": "裁切弹窗取消按钮文字",
    "modalProps": "传递给 Ant Design Modal 的额外 JSON 配置，不能覆盖受控属性",
    "beforeCrop": "打开裁切弹窗前调用的命名函数引用，返回 false 可跳过裁切",
}

COUNT_API_TRANSLATIONS = {
    "CountUp": {
        "end": ("动画结束值", "Final number of the animation"),
        "start": ("动画起始值，默认为 0", "Initial number of the animation. Defaults to 0"),
        "duration": ("动画时长，单位为秒，默认为 2", "Animation duration in seconds. Defaults to 2"),
        "delay": ("开始动画前的延迟秒数", "Delay before starting in seconds"),
        "decimals": ("小数位数，默认为 0", "Number of decimal places. Defaults to 0"),
        "decimal": ("小数分隔符，默认为 .", 'Decimal separator. Defaults to "."'),
        "separator": ("千位分隔符，默认为 ,", 'Thousands separator. Defaults to ","'),
        "prefix": ("数值前缀文字", "Text prepended to the animated number"),
        "suffix": ("数值后缀文字", "Text appended to the animated number"),
        "useEasing": ("是否使用缓动动画，默认为 true", "Whether to animate with easing. Defaults to true"),
        "useGrouping": ("是否使用千位分组，默认为 true", "Whether to group thousands. Defaults to true"),
        "useIndianSeparators": ("是否使用印度数字分组", "Whether to use Indian digit grouping"),
        "numerals": ("数字 0 到 9 的替代字形", "Numeral glyph substitutions for digits 0 through 9"),
        "redraw": (
            "属性变化时是否重新创建动画，默认为 false",
            "Whether to recreate the animation when props change. Defaults to false",
        ),
        "preserveValue": ("组件重新挂载时是否保留当前值", "Whether to preserve the current value when remounted"),
        "startOnMount": ("挂载时是否开始动画，默认为 true", "Whether to start on mount. Defaults to true"),
        "enableScrollSpy": (
            "是否在组件进入视口后开始动画，默认为 true",
            "Whether to start when the component enters the viewport. Defaults to true",
        ),
        "scrollSpyDelay": (
            "进入视口后开始动画的延迟毫秒数，默认为 0",
            "Viewport-triggered animation delay in milliseconds. Defaults to 0",
        ),
        "scrollSpyOnce": (
            "进入视口触发的动画是否只运行一次，默认为 true",
            "Whether viewport-triggered animation runs only once. Defaults to true",
        ),
        "operation": ("Dash 回调请求执行的操作", "Operation requested by a Dash callback"),
        "updateValue": ("update 操作使用的新结束值", "New end value used by the update operation"),
        "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
        "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
        "style": ("根元素内联样式", "Inline style of the root element"),
        "className": ("根元素 CSS 类名", "CSS class name of the root element"),
    },
    "CountDown": {
        "date": (
            "目标时间戳、ISO 日期字符串，受控模式下也可传剩余毫秒数",
            "Target timestamp, ISO date string, or remaining milliseconds in controlled mode",
        ),
        "daysInHours": ("是否将天数折算为小时", "Whether to display days as additional hours"),
        "zeroPadTime": (
            "时、分、秒的最少位数，默认为 2",
            "Minimum digits for hours, minutes, and seconds. Defaults to 2",
        ),
        "zeroPadDays": ("天数的最少位数，默认为 2", "Minimum digits for days. Defaults to 2"),
        "controlled": ("是否将 date 作为剩余时长处理", "Whether date is treated as a remaining duration"),
        "intervalDelay": ("计时器更新间隔毫秒数，默认为 1000", "Timer interval in milliseconds. Defaults to 1000"),
        "precision": ("计时精度毫秒数，默认为 0", "Timer precision in milliseconds. Defaults to 0"),
        "autoStart": ("挂载时是否自动开始，默认为 true", "Whether to start automatically on mount. Defaults to true"),
        "overtime": ("到达目标时间后是否继续计时", "Whether to continue after reaching the target"),
        "format": (
            "使用 D、DD、H、HH、m、mm、s、ss、S、SS 或 SSS 的显示格式",
            "Display format using D, DD, H, HH, m, mm, s, ss, S, SS, or SSS tokens",
        ),
        "completedContent": ("完成后显示的文字", "Text displayed after completion"),
        "emitTicks": (
            "是否向 Dash 同步每次 tick，默认为 false",
            "Whether to send every tick to Dash. Defaults to false",
        ),
        "operation": ("Dash 回调请求执行的操作", "Operation requested by a Dash callback"),
        "status": ("当前生命周期状态", "Current lifecycle status"),
        "total": ("最近一次状态事件的剩余总毫秒数", "Remaining total milliseconds from the latest state event"),
        "days": ("最近一次状态事件的剩余整天数", "Remaining whole days from the latest state event"),
        "hours": ("最近一次状态事件的剩余小时数", "Remaining hours from the latest state event"),
        "minutes": ("最近一次状态事件的剩余分钟数", "Remaining minutes from the latest state event"),
        "seconds": ("最近一次状态事件的剩余秒数", "Remaining seconds from the latest state event"),
        "milliseconds": ("最近一次状态事件的剩余毫秒数", "Remaining milliseconds from the latest state event"),
        "completed": ("倒计时是否已完成", "Whether the countdown has completed"),
        "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
        "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
        "style": ("根元素内联样式", "Inline style of the root element"),
        "className": ("根元素 CSS 类名", "CSS class name of the root element"),
    },
}

CHART_API_TRANSLATIONS = {
    "options": (
        "G2 v5 声明式图表配置；根 type 设置为 auto 时按需加载 AVA 自动生成图表；"
        "嵌套函数可使用 FunctionProps；options.theme 优先，否则主题跟随 ConfigProvider",
        "G2 v5 declarative chart specification; nested functions may use FunctionProps. "
        "Setting the root type to auto loads AVA on demand to generate the chart. "
        "options.theme takes precedence; otherwise the theme follows ConfigProvider",
    ),
    "events": (
        "需要订阅的 G2 事件名称列表，或按事件配置 throttle、debounce 和 maxItems",
        "G2 event names to observe, or per-event throttle, debounce, and maxItems settings",
    ),
    "responsive": (
        "是否跟随容器尺寸，支持 true、false 或 auto，默认为 auto",
        "Whether to follow the container size: true, false, or auto. Defaults to auto",
    ),
    "eventData": (
        "最近一次已订阅事件的统一信封，包含 source、name、category、sequence、timestamp 和 detail，只读",
        "Latest subscribed event envelope with source, name, category, sequence, timestamp, and detail. Read-only",
    ),
    "selectionState": (
        "当前元素、画刷或坐标轴选择状态；集合包含 count 和 truncated，只读",
        "Current element, brush, or axis selection state with count and truncated metadata. Read-only",
    ),
    "viewState": (
        "当前图表宽高和 autoFit 状态，只读",
        "Current chart dimensions and autoFit state. Read-only",
    ),
    "export": (
        "是否显示内置图片下载按钮。设为 True 时使用 PNG 默认配置；也可传入字典配置 format（png、jpeg 或 webp，"
        "默认 png）、filename（不含扩展名，默认 chart）、quality（JPEG/WebP 编码质量，默认 0.92）和 "
        "pixelRatio（输出缩放比例，默认 1），以及 label（下载按钮文字；默认跟随 ConfigProvider locale）",
        "Whether to show the built-in image download button. True uses PNG defaults; a dictionary can configure "
        "format (png, jpeg, or webp; default png), filename (without an extension; default chart), quality "
        "(JPEG/WebP encoding quality; default 0.92), pixelRatio (output scale; default 1), and label (download-button "
        "text; follows the ConfigProvider locale by default)",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "style": ("图表根元素的内联样式", "Inline style of the chart root element"),
    "className": ("图表根元素 CSS 类名", "CSS class name of the chart root element"),
}

LOTTIE_API_TRANSLATIONS = {
    "src": (
        "Lottie 动画 JSON 数据，或指向 Lottie JSON 文件的 URL/路径",
        "Parsed Lottie animation JSON or a URL/path to a Lottie JSON document",
    ),
    "autoplay": ("加载完成后是否自动播放，默认为 true", "Whether playback starts after loading. Defaults to true"),
    "loop": (
        "循环配置：false 禁用循环，true 无限循环，数字表示重复次数；默认为 true",
        "False disables looping, true loops forever, and a number sets the repeat count. Defaults to true",
    ),
    "speed": ("播放速度倍率，默认为 1", "Playback speed multiplier. Defaults to 1"),
    "direction": ("播放方向：forward 或 reverse，默认为 forward", "Playback direction. Defaults to forward"),
    "renderer": (
        "lottie-web 渲染器：svg、canvas 或 html，默认为 svg",
        "Renderer used by lottie-web. Defaults to svg",
    ),
    "rendererSettings": (
        "传递给 lottie-web 的 JSON 安全渲染器配置",
        "JSON-safe renderer-specific settings passed to lottie-web",
    ),
    "segment": ("初始播放帧范围 [start, end]", "Initial playable frame range as [start, end]"),
    "assetsPath": (
        "动画引用的外部图片资源基础 URL",
        "Base URL for external image assets referenced by the animation",
    ),
    "operation": (
        "Dash 回调请求执行的命令；处理完成后重置为 null",
        "Imperative command requested by a Dash callback. Reset to null after handling",
    ),
    "seekTarget": (
        "seek 命令使用的位置：帧号，或包含 frame、marker、percent、seconds 之一的对象",
        "Position used by the seek operation: a frame number or one of frame, marker, percent, or seconds",
    ),
    "segments": (
        "playSegments 命令使用的帧范围或标记",
        "Frame ranges or marker used by the playSegments operation",
    ),
    "queueSegments": (
        "是否将 playSegments 加入当前播放队列，而不是替换当前范围；默认为 false",
        "Queue playSegments after the current range instead of replacing it. Defaults to false",
    ),
    "status": ("当前动画生命周期状态，只读", "Current animation lifecycle state. Read-only"),
    "ready": ("当前动画源是否加载就绪，只读", "Whether the current animation source is ready. Read-only"),
    "error": (
        "最近一次动画加载错误；加载新动画源时清空，只读",
        "Latest animation loading error, cleared when a new source begins loading. Read-only",
    ),
    "marker": ("正常播放时最近经过的标记名称，只读", "Latest marker crossed during normal playback. Read-only"),
    "n_ready": ("动画就绪事件累计次数，只读", "Number of ready events. Read-only"),
    "n_play": ("播放事件累计次数，只读", "Number of play events. Read-only"),
    "n_pause": ("暂停事件累计次数，只读", "Number of pause events. Read-only"),
    "n_stop": ("停止事件累计次数，只读", "Number of stop events. Read-only"),
    "n_complete": ("播放完成事件累计次数，只读", "Number of completed playback events. Read-only"),
    "n_loop_complete": ("循环完成事件累计次数，只读", "Number of completed loops. Read-only"),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "style": ("动画根元素的内联样式", "Inline style of the animation root element"),
    "className": ("动画根元素 CSS 类名", "CSS class name of the animation root element"),
}

INFOGRAPHIC_API_TRANSLATIONS = {
    "options": (
        "AntV Infographic 语法字符串或 JSON 安全的渲染配置",
        "AntV Infographic syntax string or JSON-safe render options",
    ),
    "config": (
        "信息图初始化配置，支持 width、height、padding、template、theme、design、themeConfig、svg 和 editable；"
        "container 由组件管理，theme 默认跟随 ConfigProvider",
        "Infographic initialization settings for width, height, padding, template, theme, design, themeConfig, "
        "svg, and editable; container is managed by the component and theme follows ConfigProvider by default",
    ),
    "export": (
        "是否显示内置图片下载按钮。设为 True 时使用 PNG 默认配置；也可传入字典配置 format（png 或 svg，默认 png）、"
        "filename（不含扩展名，默认 infographic_export）、pixelRatio（PNG 输出像素比，默认 1）和 label（下载按钮文字；"
        "默认跟随 ConfigProvider locale）",
        "Whether to show the built-in image download button. True uses PNG defaults; a dictionary can configure "
        "format (png or svg; default png), filename (without an extension; default infographic_export), and "
        "pixelRatio (PNG output pixel ratio; default 1), and label (download-button text; follows the ConfigProvider "
        "locale by default)",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "style": ("信息图根元素的内联样式", "Inline style of the infographic root element"),
    "className": ("信息图根元素 CSS 类名", "CSS class name of the infographic root element"),
}

SHEET_API_TRANSLATIONS = {
    "children": (
        "表格上方的工具栏内容；其中的 SheetExport 会自动连接当前表格实例",
        "Toolbar content rendered above the sheet; nested SheetExport components connect to the current sheet automatically",
    ),
    "dataCfg": (
        "S2 数据配置，包含 fields、data，以及可选的 meta、sortParams 和 filterParams；嵌套回调支持命名 FunctionProps 引用",
        "S2 data configuration containing fields, data, and optional meta, sortParams, and filterParams; "
        "nested callbacks support named FunctionProps references",
    ),
    "options": (
        "S2 表格配置；嵌套回调支持命名 FunctionProps 引用，自定义单元格函数可从上下文读取 "
        "DataCell、Line 和 Rect；width 和 height 提供固定尺寸，未设置时回退到组件容器尺寸，adaptive 可覆盖对应维度",
        "S2 sheet options; nested callbacks support named FunctionProps references, custom cell functions receive "
        "DataCell, Line, and Rect in their context; width and height provide fixed dimensions and fall back to the "
        "component container size, while adaptive can override either dimension",
    ),
    "events": (
        "需要订阅的 S2 事件名称列表，或按事件配置 throttle、debounce 和 maxItems",
        "S2 event names to observe, or per-event throttle, debounce, and maxItems settings",
    ),
    "adaptive": (
        "自适应调整表格尺寸。设为 True 时仅跟随容器宽度；传入字典可分别控制 width 和 height，并可通过命名 "
        "getContainer 函数指定监听容器。getContainer 默认返回 S2 自身容器；设为 False 或省略时不监听尺寸变化",
        "Resize the sheet with a container. True adapts width only; a dictionary controls width and height independently "
        "and may specify the observed container with a named getContainer function. getContainer defaults to the S2 "
        "container; False or omitted disables resize observation",
    ),
    "loading": (
        "是否在表格上方显示加载遮罩，默认为 false",
        "Whether to display a loading overlay above the sheet. Defaults to false",
    ),
    "sheetType": (
        "表格类型：pivot、table 或 strategy；strategy 模式支持层级 KPI 单元格和内置 mini 图表，默认为 pivot",
        "Sheet type: pivot, table, or strategy. Strategy mode supports hierarchical KPI cells and built-in mini charts. "
        "Defaults to pivot",
    ),
    "themeCfg": (
        "S2 主题配置；未指定 name 时自动跟随 ConfigProvider 亮暗主题",
        "S2 theme configuration; when name is omitted, it follows the ConfigProvider light or dark theme",
    ),
    "themeColor": (
        "用于根据当前 S2 主题生成完整色板的品牌色；显式设置 themeCfg.palette 时以该色板为准",
        "Brand color used to generate a complete palette from the current S2 theme; an explicit "
        "themeCfg.palette takes precedence",
    ),
    "eventData": (
        "最近一次已订阅事件的统一信封；detail 保留单元格、选择、排序或筛选语义，只读",
        "Latest subscribed event envelope; detail preserves cell, selection, sort, or filter semantics. Read-only",
    ),
    "selectionState": (
        "当前单元格选择状态，包含 cells、count、truncated 和 timestamp，只读",
        "Current cell selection with cells, count, truncated, and timestamp. Read-only",
    ),
    "sortState": ("当前排序操作和时间戳，只读", "Current sort operation and timestamp. Read-only"),
    "filterState": ("当前筛选操作和时间戳，只读", "Current filter operation and timestamp. Read-only"),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "style": ("表格根元素的内联样式", "Inline style of the sheet root element"),
    "className": ("表格根元素 CSS 类名", "CSS class name of the sheet root element"),
}

SHEET_EXPORT_API_TRANSLATIONS = {
    "children": (
        "自定义导出菜单触发器；省略时显示默认的更多按钮",
        "Custom export-menu trigger; a default more button is shown when omitted",
    ),
    "copyOriginalText": (
        "复制原始数据菜单项文字；默认跟随 ConfigProvider locale，显式设置时优先",
        "Label for copying raw table data; follows the ConfigProvider locale by default, with an explicit value "
        "taking precedence",
    ),
    "copyFormatText": (
        "复制格式化数据菜单项文字；默认跟随 ConfigProvider locale，显式设置时优先",
        "Label for copying formatted table data; follows the ConfigProvider locale by default, with an explicit value "
        "taking precedence",
    ),
    "downloadOriginalText": (
        "下载原始数据菜单项文字；默认跟随 ConfigProvider locale，显式设置时优先",
        "Label for downloading raw table data; follows the ConfigProvider locale by default, with an explicit value "
        "taking precedence",
    ),
    "downloadFormatText": (
        "下载格式化数据菜单项文字；默认跟随 ConfigProvider locale，显式设置时优先",
        "Label for downloading formatted table data; follows the ConfigProvider locale by default, with an explicit value "
        "taking precedence",
    ),
    "fileName": ("CSV 下载文件名，不含扩展名，默认为 sheet", "CSV filename without an extension. Defaults to sheet"),
    "asyncExport": (
        "是否异步生成复制或下载数据，默认为 true；对应 React Export 的 async 属性",
        "Whether copy or download data is generated asynchronously. Defaults to true; maps to React Export.async",
    ),
    "dropdown": (
        "传递给 Ant Design Dropdown 的 JSON 安全配置",
        "JSON-safe configuration passed to Ant Design Dropdown",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "aria-*": ("传递给根元素的 ARIA 通配属性", "Wildcard ARIA attributes forwarded to the root element"),
    "className": ("导出控件根元素的 CSS 类名", "CSS class name of the export control root element"),
    "data-*": ("传递给根元素的 data-* 通配属性", "Wildcard data-* attributes forwarded to the root element"),
    "dir": ("根元素的文字方向，可选 ltr、rtl 或 auto", "Text direction of the root element: ltr, rtl, or auto"),
    "hidden": ("是否隐藏导出控件根元素", "Whether the export control root element is hidden"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "lang": ("根元素内容的语言代码", "Language code of the root element content"),
    "loading_state": ("Dash 提供的组件加载状态，只读", "Component loading state supplied by Dash. Read-only"),
    "role": ("根元素的 ARIA role", "ARIA role of the root element"),
    "style": ("导出控件根元素的内联样式", "Inline style of the export control root element"),
    "tabIndex": ("根元素的键盘焦点顺序", "Keyboard focus order of the root element"),
}

SHEET_SWITCHER_API_TRANSLATIONS = {
    "children": (
        "自定义维度切换触发器；省略时显示默认按钮",
        "Custom dimension-switcher trigger; a default button is shown when omitted",
    ),
    "rows": (
        "行维度配置，包含有序 items 及可选、展开和空值控制",
        "Row dimension configuration with ordered items and optional selection, expansion, and empty-state controls",
    ),
    "columns": (
        "列维度配置，包含有序 items 及可选、展开和空值控制",
        "Column dimension configuration with ordered items and optional selection, expansion, and empty-state controls",
    ),
    "values": (
        "数值字段配置；设置 selectable=True 后可控制指标显隐",
        "Value field configuration; selectable=True enables measure visibility controls",
    ),
    "sheetType": ("切换器对应的表格布局，默认为 pivot", "Sheet layout associated with the switcher. Defaults to pivot"),
    "title": ("维度切换触发器标题", "Dimension-switcher trigger title"),
    "icon": ("维度切换触发器图标", "Dimension-switcher trigger icon"),
    "popover": ("传递给 Ant Design Popover 的配置", "Configuration passed to Ant Design Popover"),
    "disabled": ("是否禁用维度切换器", "Whether the dimension switcher is disabled"),
    "contentTitleText": ("切换面板内的标题文字", "Heading displayed inside the switcher panel"),
    "resetText": ("恢复默认按钮文字", "Reset button label"),
    "innerContentClassName": ("切换面板内容区域的 CSS 类名", "CSS class name applied to the switcher content"),
    "allowExchangeHeader": (
        "是否允许字段在行维度和列维度之间移动，默认为 true",
        "Whether fields may move between row and column groups. Defaults to true",
    ),
    "result": (
        "最近一次提交的完整切换结果，包含排序与隐藏字段，只读",
        "Complete latest submission containing ordered and hidden fields. Read-only",
    ),
    "fields": (
        "最近一次提交生成的可见 rows、columns 和 values 字段，可直接写入 S2 dataCfg.fields，只读",
        "Visible rows, columns, and values generated by the latest submission, ready for S2 dataCfg.fields. Read-only",
    ),
    "n_submit": ("维度切换提交次数，只读", "Number of dimension-switcher submissions. Read-only"),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "aria-*": ("传递给根元素的 ARIA 通配属性", "Wildcard ARIA attributes forwarded to the root element"),
    "className": ("维度切换器根元素的 CSS 类名", "CSS class name of the dimension-switcher root element"),
    "data-*": ("传递给根元素的 data-* 通配属性", "Wildcard data-* attributes forwarded to the root element"),
    "dir": ("根元素的文字方向，可选 ltr、rtl 或 auto", "Text direction of the root element: ltr, rtl, or auto"),
    "hidden": ("是否隐藏维度切换器根元素", "Whether the dimension-switcher root element is hidden"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "lang": ("根元素内容的语言代码", "Language code of the root element content"),
    "loading_state": ("Dash 提供的组件加载状态，只读", "Component loading state supplied by Dash. Read-only"),
    "role": ("根元素的 ARIA role", "ARIA role of the root element"),
    "style": ("维度切换器根元素的内联样式", "Inline style of the dimension-switcher root element"),
    "tabIndex": ("根元素的键盘焦点顺序", "Keyboard focus order of the root element"),
}

COMMON_ADDITIONAL_API_TRANSLATIONS = {
    "children": "组件的子节点内容",
    "disabled": "是否禁用组件",
    "id": "用于 Dash 回调识别组件的唯一 ID",
    "key": "React 渲染列表时使用的唯一键",
    "style": "组件根元素的内联样式",
    "className": "组件根元素的 CSS 类名",
}

COMMON_API_TRANSLATIONS = {
    "children": ("组件的子节点内容", "Child content of the component"),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks"),
    "key": ("用于 React 列表渲染的唯一键", "Unique key used by React list rendering"),
    "style": ("组件根元素的内联样式", "Inline style of the component root element"),
    "className": ("组件根元素的 CSS 类名", "CSS class name of the component root element"),
    "autoFocus": ("组件挂载时是否自动获取焦点，默认为 false", "Whether to focus on mount. Defaults to false"),
    "prefixCls": ("组件 CSS 类名的前缀", "CSS class name prefix of the component"),
    "rootClassName": ("组件根元素的 CSS 类名", "CSS class name of the component root element"),
}

MEDIA_API_TRANSLATIONS = {
    "playlist": ("音频曲目列表，每项需提供稳定的 id 和媒体 URL", "Audio tracks, each with a stable ID and media URL"),
    "initialTrackId": ("初始曲目 ID，默认播放列表第一项", "Initial track ID. Defaults to the first playlist item"),
    "source": ("视频源：src URL、mp4/hls/dash 类型和可选稳定 key", "Video URL, mp4/hls/dash engine and optional stable key"),
    "poster": ("视频封面图 URL", "Video poster URL"),
    "tracks": ("WebVTT 字幕轨道列表", "WebVTT subtitle tracks"),
    "controls": ("是否显示播放器控制界面，默认 true", "Whether to show the player controls. Defaults to true"),
    "autoplay": ("是否自动播放，默认 false；可能被浏览器阻止", "Whether to autoplay. Defaults to false; browsers may block it"),
    "loop": ("是否循环播放，默认 false", "Whether to loop playback. Defaults to false"),
    "preload": (
        "浏览器预加载策略：none、metadata 或 auto，默认 metadata",
        "Browser preload policy: none, metadata or auto. Defaults to metadata",
    ),
    "command": (
        "包含递增 seq 和 action 的命令；可选 value 与 sourceKey",
        "Command with increasing seq and action; optional value and sourceKey",
    ),
    "commandResult": (
        "最近一次处理的命令序号、成功状态和错误说明，只读",
        "Last handled command sequence, success status and error reason. Read-only",
    ),
    "events": (
        "订阅事件名或事件选项；timeupdate 需显式订阅，最短间隔 500 毫秒",
        "Subscribed event names or options; timeupdate is opt-in and limited to at least 500 ms",
    ),
    "eventData": ("最近一次已订阅的 JSON 安全播放事件，只读", "Latest subscribed JSON-safe playback event. Read-only"),
}

TYPOGRAPHY_INTERACTION_API_TRANSLATIONS = {
    "n_copy": "内容复制次数，只读",
    "editing": "当前是否处于编辑状态，只读",
    "editableText": "最近一次编辑提交后的文本，只读",
}

TYPOGRAPHY_ELLIPSIS_API_TRANSLATIONS = {
    "ellipsisVisible": "当前内容是否因溢出而显示省略",
    "ellipsisExpanded": "当前可展开省略内容是否已展开",
}

EVENT_COUNTER_API_TRANSLATIONS = {
    "n_error": ("错误事件触发次数，只读", "Number of error events. Read-only"),
    "n_load": ("加载完成次数，只读", "Number of completed loads. Read-only"),
    "n_refresh": ("刷新操作次数，只读", "Number of refresh operations. Read-only"),
    "n_close": ("关闭事件触发次数，只读", "Number of close events. Read-only"),
    "n_after_close": ("关闭动画完成次数，只读", "Number of completed close animations. Read-only"),
    "n_finish": ("完成事件触发次数，只读", "Number of finish events. Read-only"),
    "n_confirm": ("确认操作次数，只读", "Number of confirm operations. Read-only"),
    "n_cancel": ("取消操作次数，只读", "Number of cancel operations. Read-only"),
    "n_resize_start": ("开始调整尺寸次数，只读", "Number of resize starts. Read-only"),
    "n_resize_end": ("完成调整尺寸次数，只读", "Number of resize completions. Read-only"),
    "n_finish_failed": ("表单提交失败次数，只读", "Number of failed form submissions. Read-only"),
    "n_modal_ok": ("裁切弹窗确认次数，只读", "Number of crop modal confirmations. Read-only"),
    "n_modal_cancel": ("裁切弹窗取消次数，只读", "Number of crop modal cancellations. Read-only"),
    "n_remove": ("移除事件触发次数，只读", "Number of remove events. Read-only"),
    "n_start": ("开始事件触发次数，只读", "Number of start events. Read-only"),
    "n_end": ("结束事件触发次数，只读", "Number of end events. Read-only"),
    "n_pause": ("暂停事件触发次数，只读", "Number of pause events. Read-only"),
    "n_pause_resume": ("暂停或继续操作次数，只读", "Number of pause or resume operations. Read-only"),
    "n_stop": ("停止事件触发次数，只读", "Number of stop events. Read-only"),
    "n_complete": ("完成事件触发次数，只读", "Number of completion events. Read-only"),
    "n_reset": ("重置操作次数，只读", "Number of reset operations. Read-only"),
    "n_update": ("更新操作次数，只读", "Number of update operations. Read-only"),
    "n_collapse": ("折叠状态变化次数，只读", "Number of collapse-state changes. Read-only"),
    "n_dragger_double_click": ("拖拽条双击次数，只读", "Number of dragger double-clicks. Read-only"),
}

ADDITIONAL_API_TRANSLATIONS = {
    "AvatarSkeleton": {
        "shape": "头像占位图形状",
        "active": "是否启用骨架屏动画",
        "size": "头像占位图尺寸",
    },
    "ButtonSkeleton": {
        "shape": "按钮占位图形状",
        "block": "按钮占位图是否填满容器宽度",
        "active": "是否启用骨架屏动画",
        "size": "按钮占位图尺寸",
    },
    "ImageSkeleton": {
        "active": "是否启用骨架屏动画",
    },
    "InputSkeleton": {
        "block": "输入框占位图是否填满容器宽度",
        "active": "是否启用骨架屏动画",
        "size": "输入框占位图尺寸",
    },
    "NodeSkeleton": {
        "active": "是否启用骨架屏动画",
    },
    "TableColumn": {
        "colSpan": "表头单元格横跨的列数",
        "minWidth": "表格布局为 auto 时的最小列宽",
        "ellipsis": "是否截断溢出的单元格内容",
        "responsive": "显示该列的响应式断点",
        "rowScope": "应用于该列单元格的 scope 属性",
        "defaultSortOrder": "默认排序顺序",
        "sortOrder": "受控排序顺序",
        "sortDirections": "支持的排序方向",
        "sortIcon": "自定义排序图标的命名渲染函数",
        "showSorterTooltip": "是否显示下一排序方向提示，或对应的 Tooltip 配置",
        "defaultFilteredValue": "默认筛选值",
        "filteredValue": "受控筛选值",
        "filtered": "筛选图标是否高亮",
        "filterResetToDefaultFilteredValue": "重置筛选时是否恢复 defaultFilteredValue",
        "filterOnClose": "关闭筛选菜单时是否触发筛选",
        "filterMultiple": "是否允许选择多个筛选值",
        "filterMode": "筛选菜单的展示模式",
        "filterSearch": "是否启用筛选搜索，或用于搜索的命名判断函数",
        "filterDropdown": "自定义筛选菜单内容或命名渲染函数",
        "filterDropdownProps": "筛选浮层的额外 Dropdown 属性",
        "filterIcon": "自定义筛选图标或命名渲染函数",
        "onFilter": "判断数据是否匹配筛选条件的命名函数",
        "onCell": "返回正文单元格属性的命名函数",
        "onHeaderCell": "返回表头单元格属性的命名函数",
        "shouldCellUpdate": "控制单元格是否重新渲染的命名判断函数",
    },
    "TreeNode": {
        "disableCheckbox": "是否禁用节点复选框",
    },
    "Message": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "content": "消息内容；组件挂载后立即调用共享 Message 实例显示",
        "config": (
            "Message 实例配置；支持 duration、getContainer、maxCount、prefixCls、rtl、stack 和 top。"
            "传入后使用该组件专属的配置实例"
        ),
        "type": "消息类型，支持 success、info、warning、error 和 loading；省略时不显示状态图标",
        "key": "Ant Design 消息唯一键；使用相同值可原位更新已有消息，也用于 React 列表标识",
        "duration": "自动关闭前等待的秒数，默认为 3；设为 0 时不自动关闭",
        "icon": "自定义消息图标",
        "pauseOnHover": "鼠标悬停时是否暂停自动关闭计时，默认为 true",
        "classNames": "消息语义 DOM 类名，可传对象或命名函数引用",
        "styles": "消息语义 DOM 内联样式，可传对象或命名函数引用",
        "operation": "销毁命令；设为 destroy 时关闭 key 指定的消息，省略 key 时关闭全部消息",
        "n_clicks": "消息被点击的次数，对应 Ant Design onClick，只读",
        "n_close": "消息关闭的次数，对应 Ant Design onClose，只读",
    },
    "Popconfirm": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "n_confirm": "确认按钮被触发的次数，只读",
        "n_cancel": "取消按钮被触发的次数，只读",
    },
    "Icon": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "icon": "带主题后缀的内置图标名称，使用 kebab-case，例如 home-outlined、twitter-square-filled 或 api-twotone",
        "twoToneColor": "双色图标的主色，或由主色和次色组成的两个颜色值",
        "children": (
            "自定义图标内容，优先于 icon；SVG 资源建议通过 children 传入 "
            "html.Img(src=get_asset_url('icon.svg'))。"
            "资源会显示在 Ant Design 图标容器中，因此 Icon 的尺寸、旋转、旋转动画、无障碍名称和点击计数仍然有效；"
            "外部 SVG 图片不会继承 CSS color，请在资源文件中设置颜色"
        ),
        "spin": "是否旋转图标",
        "rotate": "图标旋转角度",
        "ariaLabel": "图标的无障碍名称",
        "n_clicks": "图标被点击的次数",
        "debounce": "点击事件防抖；true 使用 300ms，也可传入毫秒数",
    },
    "Listy": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "items": "列表数据源；每项可在 children 或 itemRender 指定字段中直接携带 Dash 子组件，默认为空列表",
        "height": "滚动容器高度；启用虚拟滚动时必须设置",
        "itemRender": "列表项内容字段名或命名渲染函数；省略时渲染每项的 children 字段",
        "rowKey": "数据唯一键的字段名或返回唯一键的命名函数",
        "group": "分组配置，包含返回分组键的 key 函数和渲染标题的 title 函数",
        "sticky": "滚动时是否吸顶显示当前分组标题，默认为 false",
        "virtual": "是否仅渲染可视区域，默认为 false；需要同时设置 height",
        "onScroll": "滚动容器的命名原生滚动事件处理函数",
        "scrollTo": "命令式滚动请求；支持像素位置、数据项 key 或分组 groupKey",
    },
    "Text": {
        **TYPOGRAPHY_INTERACTION_API_TRANSLATIONS,
        **TYPOGRAPHY_ELLIPSIS_API_TRANSLATIONS,
    },
    "Title": {
        **TYPOGRAPHY_INTERACTION_API_TRANSLATIONS,
        **TYPOGRAPHY_ELLIPSIS_API_TRANSLATIONS,
    },
    "Paragraph": {
        **TYPOGRAPHY_INTERACTION_API_TRANSLATIONS,
        **TYPOGRAPHY_ELLIPSIS_API_TRANSLATIONS,
    },
    "Link": {
        **TYPOGRAPHY_INTERACTION_API_TRANSLATIONS,
    },
    "StyleProvider": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "layer": "是否将 Ant Design 样式放入 CSS 级联层，以降低其样式优先级",
        "hashPriority": "哈希选择器优先级；设为 high 时移除默认的 :where 降权处理",
        "ssrInline": "服务端渲染降级时是否输出内联样式",
        "transformers": "要启用的 CSS-in-JS 转换器，支持 legacyLogicalProperties、autoPrefix 和 px2rem",
        "px2rem": "启用 px2rem 转换器时传入的配置",
        "autoFocus": "组件挂载后是否自动获取焦点，默认为 false",
        "prefixCls": "组件 CSS 类名前缀",
        "rootClassName": "组件根节点的 CSS 类名",
    },
    "HappyProvider": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "应用 happy-work 波纹交互效果的按钮及其他 Ant Design 控件",
        "disabled": "是否禁用 happy-work 交互效果，默认为 false",
    },
    "EventSource": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "url": "SSE 服务连接地址",
        "events": "需要监听的服务端事件名称列表",
        "headers": "请求附带的额外请求头",
        "body": "fetch SSE 请求的请求体；对象和列表会自动编码为 JSON",
        "withCredentials": "请求是否携带 Cookie、授权头等凭据",
        "immediate": "组件挂载后是否立即建立连接",
        "autoReconnect": "连接断开后是否自动重连",
        "reconnectRetries": "最大重连次数",
        "reconnectDelay": "重连前等待的毫秒数",
        "method": "请求使用的 HTTP 方法，例如 GET 或 POST",
        "operation": "通过 Dash 回调控制连接的操作",
        "openWhenHidden": "页面不可见时是否保持连接",
        "status": "当前连接状态",
        "data": "最近一次接收的文本数据",
        "streamData": "当前连接中累计接收的完整文本",
        "streamDataThrottle": "streamData 两次更新之间的最小毫秒数，默认为 50",
        "message": "最近一次接收的消息内容",
        "lastEventId": "最近一次服务端事件 ID",
        "event": "最近一次接收的事件名称",
        "errorEvent": "最近一次连接错误信息",
    },
    "SocketIO": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "url": "Socket.IO 服务地址；省略时使用当前页面的 origin",
        "namespace": "Socket.IO namespace，默认为 /",
        "events": "通过 message 暴露的服务端事件名称；空列表表示监听所有应用事件",
        "auth": "握手时发送的 JSON 可序列化认证数据",
        "autoConnect": "组件挂载时是否自动连接，默认为 true",
        "options": "高级连接配置；包含 path、query、transports、凭据和重连参数",
        "emit": "发送应用事件的命令；支持 JSON 数据和服务端确认回执",
        "operation": "连接控制命令；处理完成后自动重置为 null",
        "status": "当前连接状态，只读",
        "message": "最近接收的应用事件及其 JSON 数据，只读",
        "acknowledgement": "最近一次请求的服务端确认回执，只读",
        "error": "最近一次连接或服务端确认回执错误，只读",
    },
    "Fragment": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "不创建额外 DOM 包装节点而直接返回的子组件",
        "tokenKeys": "需要向 Dash 暴露的 Token 名称；未知名称会被忽略，省略时返回全部可序列化 Token",
        "token": "从最近的 ConfigProvider 继承的当前 Ant Design 主题 Token，只读",
        "hashId": "从最近的 ConfigProvider 继承的当前 CSS-in-JS 哈希标识，只读",
        "locale": "从最近的 ConfigProvider 继承的当前 Ant Design 语言名称，只读",
        "theme": "根据最近的 ConfigProvider 已解析主题 Token 推断出的亮色或暗色模式，只读",
        "refreshOnChange": "视口断点变化时是否刷新断点值",
        "screens": "来自 Ant Design Grid.useBreakpoint 的当前响应式断点状态，只读",
        "activeBreakpoints": "来自 Ant Design Grid.useBreakpoint 的当前生效断点名称，只读",
    },
    "Markdown": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "Markdown 内容；content 的别名",
        "content": "需要渲染的 Markdown 内容",
        "components": "Markdown HTML 标签的自定义渲染组件",
        "streaming": "流式渲染配置",
        "config": "Marked 解析配置；嵌套 JavaScript 函数使用命名函数引用",
        "rootClassName": "XMarkdown 根元素的附加 CSS 类名",
        "className": "XMarkdown 根元素的 CSS 类名",
        "paragraphTag": "段落使用的 HTML 标签，默认为 p",
        "style": "XMarkdown 根元素的行内样式",
        "prefixCls": "CSS 类名前缀",
        "openLinksInNewTab": "链接是否在新浏览器标签页中打开，默认为 false",
        "dompurifyConfig": "清理渲染 HTML 时使用的 DOMPurify 配置",
        "protectCustomTagNewlines": "是否保护自定义标签内由空行产生的段落分隔，默认为 false",
        "disableCustomTagBlockMarkdown": "是否禁用自定义标签内的块级 Markdown 解析，默认为 false",
        "escapeRawHtml": "是否转义原始 HTML 并将其显示为文本，默认为 false",
        "debug": "是否显示 XMarkdown 调试面板，默认为 false",
        "disableDefaultStyles": "禁用全部或指定内置标签样式，默认为 false",
        "ariaLabel": "Markdown 容器的无障碍标签",
    },
    "Highlight": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "code": "需要高亮显示的源代码",
        "copyable": "是否显示复制源代码按钮",
        "language": "已注册的 Prism 语法；不支持的值回退为纯文本",
        "theme": "代码高亮主题；system 跟随当前 ConfigProvider 主题，默认为 system",
        "wrapLongLines": "是否在代码块中换行显示长行",
        "showLineNumbers": "是否显示行号",
        "ariaLabel": "高亮源代码的无障碍标签",
    },
    "TopProgress": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "由顶部加载进度条包裹的内容",
        "spinning": "是否显示不确定进度；Dash loading 状态也会启用进度条",
        "progress": "0 到 1 之间的受控进度；小于 1 时显示，等于 1 时完成",
        "delay": "进度条启用后延迟显示的毫秒数",
        "finishDelay": "进度条停用后延迟完成的毫秒数",
        "removeOnUnmount": "组件卸载时是否移除由其创建的进度条",
        "minimum": "进度条启动时使用的最小进度值",
        "easing": "进度过渡使用的 CSS 缓动函数",
        "speed": "进度过渡时长，单位为毫秒",
        "trickle": "是否启用自动递增进度",
        "trickleRate": "每次自动递增的进度值",
        "trickleSpeed": "自动递增的时间间隔，单位为毫秒",
        "showSpinner": "是否在进度条旁显示旋转指示器",
        "parent": "承载进度条标记的父元素 CSS 选择器",
        "template": "自定义进度条标记，必须包含 barSelector 以及启用时的 spinnerSelector",
        "barSelector": "在进度条模板中定位进度条元素的 CSS 选择器",
        "spinnerSelector": "在进度条模板中定位旋转指示器的 CSS 选择器",
        "positionUsing": "定位策略；空字符串表示由 NProgress 自动选择",
        "color": "进度条、光晕和旋转指示器的颜色",
        "height": "进度条高度，单位为像素",
        "zIndex": "进度条和旋转指示器的 CSS 层叠顺序",
    },
    "DragDropProvider": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "参与当前拖拽上下文的组件",
        "eventTypes": "发布到 dragEvent 的生命周期事件类型；默认不发布 dragMove，以避免每次指针移动都触发 Dash 更新",
        "dragMoveThrottle": "两次 dragMove 更新之间的最小毫秒数",
        "pointerActivationDistance": "开始拖拽前指针需要移动的像素距离；省略时使用 DndKit 默认约束",
        "boundarySelector": "匹配被拖动元素最近一层祖先的 CSS 选择器；拖动范围限制在该祖先内，未匹配时不限制",
        "dragEvent": "最近一次可 JSON 序列化的拖拽生命周期事件",
        "activeId": "当前拖拽项标识；空闲时为 null",
        "overId": "当前放置目标标识；没有目标时为 null",
        "status": "当前拖拽上下文状态",
    },
    "Tree": {
        "selectedNodes": "最近一次选择操作涉及的节点数据，只读",
        "checkedNodes": "最近一次勾选操作涉及的节点数据，只读",
        "halfCheckedKeys": "最近一次勾选操作产生的半选节点键，只读",
        "eventKey": "最近一次树交互涉及的节点键，只读",
        "eventType": "最近一次树交互类型，只读",
        "loadedNode": "最近一次异步加载的节点数据，只读",
        "dropInfo": "最近一次拖放操作的详细数据，只读",
    },
    "DirectoryTree": {
        "selectedNodes": "最近一次选择操作涉及的节点数据，只读",
        "checkedNodes": "最近一次勾选操作涉及的节点数据，只读",
        "halfCheckedKeys": "最近一次勾选操作产生的半选节点键，只读",
        "eventKey": "最近一次树交互涉及的节点键，只读",
        "eventType": "最近一次树交互类型，只读",
        "loadedNode": "最近一次异步加载的节点数据，只读",
        "dropInfo": "最近一次拖放操作的详细数据，只读",
    },
    "Upload": {
        "changedFile": "最近一次 onChange 对应的文件数据，只读",
        "changeEvent": "最近一次上传进度事件数据，只读",
        "previewedFile": "最近一次请求预览的文件数据，只读",
        "downloadFile": "最近一次请求下载的文件数据，只读",
        "removedFile": "最近一次请求移除的文件数据，只读",
        "dropFiles": "最近一次拖放到上传区域的文件数据，只读",
    },
    "UploadDragger": {
        "changedFile": "最近一次 onChange 对应的文件数据，只读",
        "changeEvent": "最近一次上传进度事件数据，只读",
        "previewedFile": "最近一次请求预览的文件数据，只读",
        "downloadFile": "最近一次请求下载的文件数据，只读",
        "removedFile": "最近一次请求移除的文件数据，只读",
        "dropFiles": "最近一次拖放到上传区域的文件数据，只读",
    },
    "Draggable": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "dragId": "在最近一层 DragDropProvider 中唯一的拖拽项标识",
        "alignment": "拖拽浮层的水平和垂直对齐方式",
        "isDragging": "当前实体是否正在被拖拽",
        "isDropping": "当前实体是否正在播放放置动画",
        "isDragSource": "当前实体是否为活动拖拽源",
        "children": "拖拽项内容",
        "tag": "包装器渲染的 HTML 元素标签",
        "data": "附加到拖拽实体的可 JSON 序列化数据",
        "type": "供放置目标 accept 规则使用的实体类型",
    },
    "Droppable": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "dropId": "在最近一层 DragDropProvider 中唯一的放置目标标识",
        "accept": "当前放置目标接受的拖拽项类型",
        "collisionPriority": "碰撞优先级；目标重叠时数值较高者优先",
        "isDropTarget": "当前实体是否为活动放置目标",
        "children": "放置目标内容",
        "tag": "包装器渲染的 HTML 元素标签",
        "data": "附加到拖拽实体的可 JSON 序列化数据",
        "type": "供放置目标 accept 规则使用的实体类型",
    },
    "Sortable": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "sortableId": "在最近一层 DragDropProvider 中唯一的排序项标识",
        "index": "排序项在当前分组中的零基索引",
        "asChild": "是否克隆唯一 React 子节点并直接附加排序行为，而不渲染包装元素",
        "handle": "专用拖拽手柄按钮内容；省略时可从整个排序项开始拖拽",
        "handleAriaLabel": "生成的拖拽手柄按钮的无障碍标签",
        "handleClassName": "生成的拖拽手柄按钮 CSS 类名",
        "handleStyle": "生成的拖拽手柄按钮内联样式",
        "group": "可选的排序分组标识",
        "accept": "当前排序目标接受的拖拽项类型",
        "disabled": "禁用拖拽和放置角色，或分别禁用其中一种角色",
        "collisionPriority": "碰撞优先级；目标重叠时数值较高者优先",
        "transition": "排序动画配置；设为 null 可禁用过渡",
        "alignment": "拖拽浮层的水平和垂直对齐方式",
        "isDragging": "当前实体是否正在被拖拽",
        "isDropping": "当前实体是否正在播放放置动画",
        "isDragSource": "当前实体是否为活动拖拽源",
        "isDropTarget": "当前实体是否为活动放置目标",
        "data": "附加到拖拽实体的可 JSON 序列化数据",
        "children": "排序项内容",
        "tag": "包装器渲染的 HTML 元素标签",
        "type": "供放置目标 accept 规则使用的实体类型",
    },
    "DragOverlay": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        "children": "仅在拖拽操作进行时渲染的浮层内容",
        "tag": "拖拽浮层渲染的 HTML 元素标签",
        "dropAnimation": "放置动画配置；设为 null 可禁用动画",
        "style": "拖拽浮层元素的内联样式",
    },
    "ImgCrop": {
        **COMMON_ADDITIONAL_API_TRANSLATIONS,
        **IMG_CROP_API_TRANSLATIONS,
    },
}


def normalize_locale(value) -> str:
    if isinstance(value, dict):
        value = value.get("locale")
    normalized = str(value or "").replace("_", "-").lower()
    return ENGLISH_LOCALE if normalized == "en" or normalized.startswith("en-") else DEFAULT_LOCALE


@lru_cache(maxsize=None)
def load_translation(locale: str) -> NullTranslations:
    normalized = normalize_locale(locale)
    return Translations.load(LOCALE_PATH, locales=[LOCALE_NAMES[normalized]], domain=DOMAIN)


@lru_cache(maxsize=None)
def catalog_messages(locale: str) -> dict[str, str]:
    normalized = normalize_locale(locale)
    path = LOCALE_PATH / LOCALE_NAMES[normalized] / "LC_MESSAGES" / f"{DOMAIN}.mo"
    with path.open("rb") as stream:
        catalog = read_mo(stream)
    return {
        message.id: message.string
        for message in catalog
        if message.id and isinstance(message.id, str) and isinstance(message.string, str)
    }


def translate(message_id: str, locale=DEFAULT_LOCALE, fallback: str | None = None) -> str:
    """Translate a stable message ID using an explicit Dash locale."""
    normalized = normalize_locale(locale)
    translated = load_translation(normalized).gettext(message_id)
    if translated != message_id:
        return translated
    chinese = load_translation(DEFAULT_LOCALE).gettext(message_id)
    if chinese != message_id:
        return chinese
    if fallback is not None:
        return fallback
    raise KeyError(f"Missing documentation translation: {message_id!r} ({normalized})")


def text(key: str, locale=DEFAULT_LOCALE) -> str:
    return translate(f"ui.{key}", locale)


def category_title(category: str, locale=DEFAULT_LOCALE, chinese_titles=None) -> str:
    del chinese_titles
    return translate(f"category.{category}", locale, category)


def page_title(page, locale=DEFAULT_LOCALE) -> str:
    return translate(f"page.{page.key}.title", locale, page.title)


def demo_text(demo, locale=DEFAULT_LOCALE) -> tuple[str, str]:
    title = translate(f"demo.{demo.id}.title", locale, demo.title)
    description = translate(f"demo.{demo.id}.description", locale, demo.description)
    return title, description.rstrip().rstrip("。.")


def semantic_slot_paths(shape: dict, prefix: str = "") -> list[str]:
    paths: list[str] = []
    if prefix and (shape.get("$string") or shape.get("$style")):
        paths.append(prefix)
    for key, nested_shape in shape.items():
        if key.startswith("$"):
            continue
        path = f"{prefix}.{key}" if prefix else key
        if nested_shape is None:
            paths.append(path)
        else:
            paths.extend(semantic_slot_paths(nested_shape, path))
    return paths


def component_api_description(  # noqa: C901
    component_name: str,
    property_name: str,
    fallback: str,
    locale=DEFAULT_LOCALE,
) -> str:
    normalized = normalize_locale(locale)
    semantic_definition = SEMANTIC_DOM.get(component_name, {}).get(property_name)
    if semantic_definition is not None:
        slots = ", ".join(semantic_slot_paths(semantic_definition))
        if normalized == DEFAULT_LOCALE:
            kind = "CSS 类名" if property_name == "classNames" else "内联样式"
            return f"语义化 DOM {kind}配置，支持对象或命名函数引用。可配置节点：{slots}"
        kind = "CSS class name" if property_name == "classNames" else "inline style"
        return f"Semantic DOM {kind} configuration as an object or named function reference. Slots: {slots}."
    additional_translation = ADDITIONAL_API_TRANSLATIONS.get(component_name, {}).get(property_name)
    if additional_translation and normalized == DEFAULT_LOCALE:
        return additional_translation.rstrip("。.")
    if component_name in {"AudioPlayer", "VideoPlayer"} and property_name in MEDIA_API_TRANSLATIONS:
        return MEDIA_API_TRANSLATIONS[property_name][0 if normalized == DEFAULT_LOCALE else 1]
    event_counter_translation = EVENT_COUNTER_API_TRANSLATIONS.get(property_name)
    if event_counter_translation:
        return event_counter_translation[0 if normalized == DEFAULT_LOCALE else 1]
    count_translation = COUNT_API_TRANSLATIONS.get(component_name, {}).get(property_name)
    if count_translation:
        return count_translation[0 if normalized == DEFAULT_LOCALE else 1]
    g2_translation = CHART_API_TRANSLATIONS.get(property_name) if component_name == "Chart" else None
    if g2_translation:
        return g2_translation[0 if normalized == DEFAULT_LOCALE else 1]
    lottie_translation = LOTTIE_API_TRANSLATIONS.get(property_name) if component_name == "Lottie" else None
    if lottie_translation:
        return lottie_translation[0 if normalized == DEFAULT_LOCALE else 1]
    infographic_translation = INFOGRAPHIC_API_TRANSLATIONS.get(property_name) if component_name == "Infographic" else None
    if infographic_translation:
        return infographic_translation[0 if normalized == DEFAULT_LOCALE else 1]
    sheet_translation = SHEET_API_TRANSLATIONS.get(property_name) if component_name == "Sheet" else None
    if sheet_translation:
        return sheet_translation[0 if normalized == DEFAULT_LOCALE else 1]
    sheet_export_translation = SHEET_EXPORT_API_TRANSLATIONS.get(property_name) if component_name == "SheetExport" else None
    if sheet_export_translation:
        return sheet_export_translation[0 if normalized == DEFAULT_LOCALE else 1]
    sheet_switcher_translation = SHEET_SWITCHER_API_TRANSLATIONS.get(property_name) if component_name == "SheetSwitcher" else None
    if sheet_switcher_translation:
        return sheet_switcher_translation[0 if normalized == DEFAULT_LOCALE else 1]
    if component_name == "ImgCrop" and normalized == DEFAULT_LOCALE:
        translated = IMG_CROP_API_TRANSLATIONS.get(property_name)
        if translated:
            return translated
    if property_name == "persisted_props" and component_name in PERSISTED_PROPS_BY_COMPONENT:
        persisted_props = ", ".join(PERSISTED_PROPS_BY_COMPONENT[component_name])
        if normalized == DEFAULT_LOCALE:
            return f"用户交互后需要持久化的受控属性列表，默认为 {persisted_props}"
        return f"Controlled properties persisted after user interaction. Defaults to {persisted_props}."
    if property_name in PERSISTENCE_API_TRANSLATIONS[normalized]:
        return PERSISTENCE_API_TRANSLATIONS[normalized][property_name].rstrip("。.")
    message_id = f"api.{component_name}.{property_name}"
    if message_id not in catalog_messages(normalized):
        common_translation = COMMON_API_TRANSLATIONS.get(property_name)
        if common_translation:
            return common_translation[0 if normalized == DEFAULT_LOCALE else 1]
    description = translate(message_id, locale, fallback)
    if normalized == DEFAULT_LOCALE:
        return description.rstrip().rstrip("。")
    return description


def button_api_description(property_name: str, fallback: str, locale=DEFAULT_LOCALE) -> str:
    return component_api_description("Button", property_name, fallback, locale)


def document_text(message_id: str, locale=DEFAULT_LOCALE) -> str:
    return translate(message_id, locale)


def messages_with_prefix(locale: str, prefix: str) -> dict[str, str]:
    return {key.removeprefix(prefix): value for key, value in catalog_messages(locale).items() if key.startswith(prefix)}


CONTENT_EN = messages_with_prefix(ENGLISH_LOCALE, "content.")


CONTENT_TRANSLATOR = ContentTranslator(CONTENT_EN)
DEMO_TEXT_EN = {
    demo_id: (
        translate(f"demo.{demo_id}.title", ENGLISH_LOCALE),
        translate(f"demo.{demo_id}.description", ENGLISH_LOCALE),
    )
    for demo_id in {
        key.removeprefix("demo.").removesuffix(".title")
        for key in catalog_messages(ENGLISH_LOCALE)
        if key.startswith("demo.") and key.endswith(".title")
    }
}


@lru_cache(maxsize=1)
def component_prop_names() -> dict[str, set[str]]:
    metadata = component_api_metadata()
    names = {component["displayName"]: set(component.get("props", {})) for component in metadata.values()}

    if API_PATH.exists():
        components = json.loads(API_PATH.read_text(encoding="utf-8")).get("components", {})
        for component_name, component in components.items():
            names.setdefault(component_name, set()).update(
                prop["property"] for prop in component.get("props", []) if prop.get("global_config")
            )
    return names


@lru_cache(maxsize=1)
def api_fallback_descriptions() -> dict[str, dict[str, str]]:
    if not API_PATH.exists():
        return {}
    components = json.loads(API_PATH.read_text(encoding="utf-8")).get("components", {})
    return {
        component_name: {prop["property"]: prop.get("description", "") for prop in component.get("props", [])}
        for component_name, component in components.items()
    }


def api_descriptions(component_name: str) -> dict[str, tuple[str, str]]:
    prefix = f"api.{component_name}."
    properties = {key.removeprefix(prefix) for key in catalog_messages(DEFAULT_LOCALE) if key.startswith(prefix)}
    properties.intersection_update(component_prop_names().get(component_name, properties))
    properties.update(COUNT_API_TRANSLATIONS.get(component_name, {}))
    properties.update(ADDITIONAL_API_TRANSLATIONS.get(component_name, {}))
    if component_name == "Chart":
        properties.update(CHART_API_TRANSLATIONS)
    if component_name == "Lottie":
        properties.update(LOTTIE_API_TRANSLATIONS)
    if component_name == "Infographic":
        properties.update(INFOGRAPHIC_API_TRANSLATIONS)
    if component_name == "Sheet":
        properties.update(SHEET_API_TRANSLATIONS)
    if component_name == "SheetExport":
        properties.update(SHEET_EXPORT_API_TRANSLATIONS)
    if component_name == "SheetSwitcher":
        properties.update(SHEET_SWITCHER_API_TRANSLATIONS)
    if component_name in PERSISTED_PROPS_BY_COMPONENT:
        properties.update(PERSISTENCE_API_TRANSLATIONS[DEFAULT_LOCALE])
    return {
        property_name: (
            component_api_description(
                component_name,
                property_name,
                api_fallback_descriptions().get(component_name, {}).get(property_name, ""),
                DEFAULT_LOCALE,
            ),
            component_api_description(
                component_name,
                property_name,
                api_fallback_descriptions().get(component_name, {}).get(property_name, ""),
                ENGLISH_LOCALE,
            ),
        )
        for property_name in properties
    }


def api_group(*component_names: str) -> dict[str, dict[str, tuple[str, str]]]:
    return {name: api_descriptions(name) for name in component_names}


ANCHOR_API_DESCRIPTIONS = api_descriptions("Anchor")
AUTO_COMPLETE_API_DESCRIPTIONS = api_descriptions("AutoComplete")
CASCADER_API_DESCRIPTIONS = api_group("Cascader", "CascaderPanel")
CHECKBOX_API_DESCRIPTIONS = api_group("Checkbox", "CheckboxGroup")
COLOR_PICKER_API_DESCRIPTIONS = api_descriptions("ColorPicker")
DATE_PICKER_API_DESCRIPTIONS = api_group("DatePicker", "DateRangePicker")
FORM_API_DESCRIPTIONS = api_group("Form", "FormItem", "FormList", "FormProvider", "FormErrorList")
INPUT_API_DESCRIPTIONS = api_group("Input", "PasswordInput", "SearchInput", "TextAreaInput", "OTPInput")
INPUT_NUMBER_API_DESCRIPTIONS = api_descriptions("InputNumber")
MENTIONS_API_DESCRIPTIONS = api_group("Mentions")
RADIO_API_DESCRIPTIONS = api_group("Radio", "RadioGroup", "RadioButton")
RATE_API_DESCRIPTIONS = api_descriptions("Rate")
SELECT_API_DESCRIPTIONS = api_descriptions("Select")
SLIDER_API_DESCRIPTIONS = api_descriptions("Slider")
SWITCH_API_DESCRIPTIONS = api_descriptions("Switch")
TIME_PICKER_API_DESCRIPTIONS = api_group("TimePicker", "TimeRangePicker")
TRANSFER_API_DESCRIPTIONS = api_descriptions("Transfer")
TREE_SELECT_API_DESCRIPTIONS = api_group("TreeSelect", "TreeSelectNode")
UPLOAD_API_DESCRIPTIONS = api_group("Upload", "UploadDragger")
AVATAR_API_DESCRIPTIONS = api_group("Avatar", "AvatarGroup")
BADGE_API_DESCRIPTIONS = api_group("Badge", "Ribbon")
CALENDAR_API_DESCRIPTIONS = api_descriptions("Calendar")
CARD_API_DESCRIPTIONS = api_group("Card", "CardGrid", "CardMeta")
CAROUSEL_API_DESCRIPTIONS = api_descriptions("Carousel")
COLLAPSE_API_DESCRIPTIONS = api_group("Collapse", "CollapsePanel")
DESCRIPTIONS_API_DESCRIPTIONS = api_descriptions("Descriptions")
EMPTY_API_DESCRIPTIONS = api_descriptions("Empty")
IMAGE_API_DESCRIPTIONS = api_group("Image", "ImagePreviewGroup")
LISTY_API_DESCRIPTIONS = api_descriptions("Listy")
POPOVER_API_DESCRIPTIONS = api_descriptions("Popover")
QR_CODE_API_DESCRIPTIONS = api_descriptions("QRCode")
SEGMENTED_API_DESCRIPTIONS = api_descriptions("Segmented")
STATISTIC_API_DESCRIPTIONS = api_group("Statistic", "StatisticTimer")
TABLE_API_DESCRIPTIONS = api_group(
    "Table",
    "TableColumn",
    "TableColumnGroup",
    "TableSummary",
    "TableSummaryRow",
    "TableSummaryCell",
)
TAG_API_DESCRIPTIONS = api_group("Tag", "CheckableTag", "CheckableTagGroup")
TIMELINE_API_DESCRIPTIONS = api_group("Timeline", "TimelineItem")
TOOLTIP_API_DESCRIPTIONS = api_descriptions("Tooltip")
TOUR_API_DESCRIPTIONS = api_descriptions("Tour")
TREE_API_DESCRIPTIONS = api_group("Tree", "TreeNode", "DirectoryTree")
BREADCRUMB_API_DESCRIPTIONS = api_descriptions("Breadcrumb")
DROP_DOWN_API_DESCRIPTIONS = api_descriptions("Dropdown")
MENU_API_DESCRIPTIONS = api_group("Menu", "MenuItem", "MenuDivider", "MenuItemGroup", "SubMenu")
PAGINATION_API_DESCRIPTIONS = api_descriptions("Pagination")
STEPS_API_DESCRIPTIONS = api_descriptions("Steps")
TABS_API_DESCRIPTIONS = api_descriptions("Tabs")
TAB_PANE_API_DESCRIPTIONS = api_descriptions("TabPane")
ALERT_API_DESCRIPTIONS = api_descriptions("Alert")
DRAWER_API_DESCRIPTIONS = api_descriptions("Drawer")
MESSAGE_API_DESCRIPTIONS = api_descriptions("Message")
MODAL_API_DESCRIPTIONS = api_group("Modal", "ModalConfirm")
NOTIFICATION_API_DESCRIPTIONS = api_descriptions("Notification")
POPCONFIRM_API_DESCRIPTIONS = api_descriptions("Popconfirm")
PROGRESS_API_DESCRIPTIONS = api_descriptions("Progress")
RESULT_API_DESCRIPTIONS = api_descriptions("Result")
SKELETON_API_DESCRIPTIONS = api_group(
    "Skeleton",
    "SkeletonAvatar",
    "SkeletonButton",
    "SkeletonImage",
    "SkeletonInput",
    "SkeletonNode",
)
SPIN_API_DESCRIPTIONS = api_descriptions("Spin")
WATERMARK_API_DESCRIPTIONS = api_descriptions("Watermark")
BUTTON_API_DESCRIPTIONS = api_descriptions("Button")
FLOAT_BUTTON_API_DESCRIPTIONS = api_group("FloatButton", "FloatButtonGroup", "BackTop")
ICON_API_DESCRIPTIONS = api_group("Icon", "IconFont")
TYPOGRAPHY_API_DESCRIPTIONS = api_group("Typography", "Title", "Text", "Paragraph", "Link")
DIVIDER_API_DESCRIPTIONS = api_descriptions("Divider")
FLEX_API_DESCRIPTIONS = api_descriptions("Flex")
GRID_API_DESCRIPTIONS = api_group("Row", "Col")
LAYOUT_API_DESCRIPTIONS = api_group("Layout", "Header", "Sider", "Content", "Footer")
MASONRY_API_DESCRIPTIONS = api_descriptions("Masonry")
SPACE_API_DESCRIPTIONS = api_group("Space", "CompactSpace", "AddonSpace")
SPLITTER_API_DESCRIPTIONS = api_group("Splitter", "SplitterPanel")
AFFIX_API_DESCRIPTIONS = api_descriptions("Affix")
APP_API_DESCRIPTIONS = api_descriptions("App")
BORDER_BEAM_API_DESCRIPTIONS = api_descriptions("BorderBeam")
CONFIG_PROVIDER_API_DESCRIPTIONS = api_descriptions("ConfigProvider")
STYLE_PROVIDER_API_DESCRIPTIONS = api_descriptions("StyleProvider")
HAPPY_PROVIDER_API_DESCRIPTIONS = api_descriptions("HappyProvider")
EXTENSION_API_DESCRIPTIONS = api_group(
    "EventSource",
    "SocketIO",
    "Fragment",
    "TopProgress",
    "DragDropProvider",
    "Draggable",
    "Droppable",
    "Sortable",
    "DragOverlay",
    "ImgCrop",
    "Lottie",
)
MARKDOWN_API_DESCRIPTIONS = api_descriptions("Markdown")
HIGHLIGHT_API_DESCRIPTIONS = api_descriptions("Highlight")
COUNT_UP_API_DESCRIPTIONS = api_descriptions("CountUp")
COUNTDOWN_API_DESCRIPTIONS = api_descriptions("CountDown")
CHART_API_DESCRIPTIONS = api_descriptions("Chart")
INFOGRAPHIC_API_DESCRIPTIONS = api_descriptions("Infographic")
SHEET_API_DESCRIPTIONS = api_descriptions("Sheet")
SHEET_EXPORT_API_DESCRIPTIONS = api_descriptions("SheetExport")
SHEET_SWITCHER_API_DESCRIPTIONS = api_descriptions("SheetSwitcher")

COMPONENT_API_DESCRIPTIONS = {
    "Anchor": ANCHOR_API_DESCRIPTIONS,
    "AutoComplete": AUTO_COMPLETE_API_DESCRIPTIONS,
    **CASCADER_API_DESCRIPTIONS,
    **CHECKBOX_API_DESCRIPTIONS,
    "ColorPicker": COLOR_PICKER_API_DESCRIPTIONS,
    **DATE_PICKER_API_DESCRIPTIONS,
    **FORM_API_DESCRIPTIONS,
    **INPUT_API_DESCRIPTIONS,
    "InputNumber": INPUT_NUMBER_API_DESCRIPTIONS,
    **MENTIONS_API_DESCRIPTIONS,
    **RADIO_API_DESCRIPTIONS,
    "Rate": RATE_API_DESCRIPTIONS,
    "Select": SELECT_API_DESCRIPTIONS,
    "Slider": SLIDER_API_DESCRIPTIONS,
    "Switch": SWITCH_API_DESCRIPTIONS,
    **TIME_PICKER_API_DESCRIPTIONS,
    "Transfer": TRANSFER_API_DESCRIPTIONS,
    **TREE_SELECT_API_DESCRIPTIONS,
    **UPLOAD_API_DESCRIPTIONS,
    **AVATAR_API_DESCRIPTIONS,
    **BADGE_API_DESCRIPTIONS,
    "Calendar": CALENDAR_API_DESCRIPTIONS,
    **CARD_API_DESCRIPTIONS,
    "Carousel": CAROUSEL_API_DESCRIPTIONS,
    **COLLAPSE_API_DESCRIPTIONS,
    "Descriptions": DESCRIPTIONS_API_DESCRIPTIONS,
    "Empty": EMPTY_API_DESCRIPTIONS,
    **IMAGE_API_DESCRIPTIONS,
    "Listy": LISTY_API_DESCRIPTIONS,
    "Popover": POPOVER_API_DESCRIPTIONS,
    "QRCode": QR_CODE_API_DESCRIPTIONS,
    "Segmented": SEGMENTED_API_DESCRIPTIONS,
    **STATISTIC_API_DESCRIPTIONS,
    **TABLE_API_DESCRIPTIONS,
    **TAG_API_DESCRIPTIONS,
    **TIMELINE_API_DESCRIPTIONS,
    "Tooltip": TOOLTIP_API_DESCRIPTIONS,
    "Tour": TOUR_API_DESCRIPTIONS,
    **TREE_API_DESCRIPTIONS,
    "Breadcrumb": BREADCRUMB_API_DESCRIPTIONS,
    "Dropdown": DROP_DOWN_API_DESCRIPTIONS,
    **MENU_API_DESCRIPTIONS,
    "Pagination": PAGINATION_API_DESCRIPTIONS,
    "Steps": STEPS_API_DESCRIPTIONS,
    "Tabs": TABS_API_DESCRIPTIONS,
    "TabPane": TAB_PANE_API_DESCRIPTIONS,
    **ALERT_API_DESCRIPTIONS,
    "Drawer": DRAWER_API_DESCRIPTIONS,
    "Message": MESSAGE_API_DESCRIPTIONS,
    **MODAL_API_DESCRIPTIONS,
    "Notification": NOTIFICATION_API_DESCRIPTIONS,
    "Popconfirm": POPCONFIRM_API_DESCRIPTIONS,
    "Progress": PROGRESS_API_DESCRIPTIONS,
    "Result": RESULT_API_DESCRIPTIONS,
    **SKELETON_API_DESCRIPTIONS,
    "Spin": SPIN_API_DESCRIPTIONS,
    "Watermark": WATERMARK_API_DESCRIPTIONS,
    "Button": BUTTON_API_DESCRIPTIONS,
    **FLOAT_BUTTON_API_DESCRIPTIONS,
    **ICON_API_DESCRIPTIONS,
    **TYPOGRAPHY_API_DESCRIPTIONS,
    "Divider": DIVIDER_API_DESCRIPTIONS,
    "Flex": FLEX_API_DESCRIPTIONS,
    **GRID_API_DESCRIPTIONS,
    **LAYOUT_API_DESCRIPTIONS,
    **MASONRY_API_DESCRIPTIONS,
    **SPACE_API_DESCRIPTIONS,
    **SPLITTER_API_DESCRIPTIONS,
    "Affix": AFFIX_API_DESCRIPTIONS,
    "App": APP_API_DESCRIPTIONS,
    "BorderBeam": BORDER_BEAM_API_DESCRIPTIONS,
    "ConfigProvider": CONFIG_PROVIDER_API_DESCRIPTIONS,
    "StyleProvider": STYLE_PROVIDER_API_DESCRIPTIONS,
    "HappyProvider": HAPPY_PROVIDER_API_DESCRIPTIONS,
    **EXTENSION_API_DESCRIPTIONS,
    "Markdown": MARKDOWN_API_DESCRIPTIONS,
    "Highlight": HIGHLIGHT_API_DESCRIPTIONS,
    "CountUp": COUNT_UP_API_DESCRIPTIONS,
    "CountDown": COUNTDOWN_API_DESCRIPTIONS,
    "Chart": CHART_API_DESCRIPTIONS,
    "Infographic": INFOGRAPHIC_API_DESCRIPTIONS,
    "Sheet": SHEET_API_DESCRIPTIONS,
    "SheetExport": SHEET_EXPORT_API_DESCRIPTIONS,
    "SheetSwitcher": SHEET_SWITCHER_API_DESCRIPTIONS,
}


def localize_source(source: str, locale=DEFAULT_LOCALE) -> str:
    if normalize_locale(locale) != ENGLISH_LOCALE:
        return source
    return CONTENT_TRANSLATOR.replace(source)


def localize_component(value: T, locale=DEFAULT_LOCALE) -> T:
    """Translate known user-facing strings in a freshly-created demo tree."""
    return cast(T, localize_component_value(copy.deepcopy(value), locale))


def localize_component_value(value, locale):
    if isinstance(value, str):
        return CONTENT_TRANSLATOR.replace(value) if normalize_locale(locale) == ENGLISH_LOCALE else value
    if isinstance(value, list):
        return [localize_component_value(item, locale) for item in value]
    if isinstance(value, tuple):
        return tuple(localize_component_value(item, locale) for item in value)
    if isinstance(value, dict):
        return {key: localize_component_value(item, locale) for key, item in value.items()}
    if isinstance(value, Component):
        for prop_name in value._prop_names:
            if hasattr(value, prop_name):
                setattr(value, prop_name, localize_component_value(getattr(value, prop_name), locale))
        wildcard_props = (
            prop_name for prop_name in vars(value) if not prop_name.startswith("_") and prop_name not in value._prop_names
        )
        for prop_name in wildcard_props:
            setattr(value, prop_name, localize_component_value(getattr(value, prop_name), locale))
    return value
