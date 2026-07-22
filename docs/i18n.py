"""Internationalization helpers for the documentation application."""

from __future__ import annotations

from dash.development.base_component import Component

DEFAULT_LOCALE = "zh-cn"
ENGLISH_LOCALE = "en-us"

UI_TEXT = {
    "zh-cn": {
        "overview": "概览",
        "overview_description": "组件文档已按 Markdown、示例实现和生成 API 分层管理",
        "overview_empty": "首页概览内容待补充",
        "collapse_menu": "展开/收起菜单",
        "search_short": "Ctrl+K",
        "search_tooltip": "唤出搜索面板",
        "search_placeholder": "输入组件名称搜索...",
        "search_title": "搜索文档",
        "search_empty": "没有找到匹配结果",
        "search_select": "选择",
        "search_move": "上下切换",
        "search_close": "关闭面板",
        "search_back": "返回上一级",
        "system_theme": "跟随系统",
        "light_theme": "浅色主题",
        "dark_theme": "暗黑主题",
        "language_tooltip": "中文 / English",
        "direction_ltr_tooltip": "LTR",
        "direction_rtl_tooltip": "RTL",
        "code_title": "示例代码",
        "open_demo": "新窗口打开示例",
        "view_code": "查看示例代码",
        "more_actions": "更多操作",
        "dash": "Dash",
        "dash_specific": "Dash 专属",
        "property": "属性",
        "description": "说明",
        "type": "类型",
        "default": "默认值",
        "python_type": "Python 类型",
        "effective_default": "有效默认值",
        "version": "版本",
        "global_config": "全局配置",
        "demo_pending": "示例整理中",
        "not_found": "页面不存在",
        "document_title": "Dash Ant Design 组件文档",
    },
    "en-us": {
        "overview": "Overview",
        "overview_description": "Component docs are organized into Markdown, executable demos, and generated APIs.",
        "overview_empty": "Overview content is coming soon",
        "collapse_menu": "Expand/collapse menu",
        "search_short": "Ctrl+K",
        "search_tooltip": "Open search panel",
        "search_placeholder": "Type a component name to search...",
        "search_title": "Search documentation",
        "search_empty": "No matching results found",
        "search_select": "select",
        "search_move": "move",
        "search_close": "close",
        "search_back": "back",
        "system_theme": "System theme",
        "light_theme": "Light theme",
        "dark_theme": "Dark theme",
        "language_tooltip": "English / 中文",
        "direction_ltr_tooltip": "LTR",
        "direction_rtl_tooltip": "RTL",
        "code_title": "Demo code",
        "open_demo": "Open demo in a new window",
        "view_code": "View demo code",
        "more_actions": "more actions",
        "dash": "Dash",
        "dash_specific": "Dash-specific",
        "property": "Property",
        "description": "Description",
        "type": "Type",
        "default": "Default",
        "python_type": "Python type",
        "effective_default": "Effective default",
        "version": "Version",
        "global_config": "Global config",
        "demo_pending": "Demo coming soon",
        "not_found": "Page not found",
        "document_title": "Dash Ant Design Documentation",
    },
}

CATEGORY_TITLES_EN = {
    "general": "General",
    "layout": "Layout",
    "navigation": "Navigation",
    "data-entry": "Data Entry",
    "data-display": "Data Display",
    "feedback": "Feedback",
    "other": "Other",
    "extensions": "Extensions",
}

DEMO_TEXT_EN = {
    "button": ("Type presets", "Use type to apply preset button styles."),
    "button-color-variant": ("Colors and variants", "Combine color and variant."),
    "button-icon": ("Button icons", "Add icons with the icon property."),
    "button-icon-placement": ("Icon placement", "Switch the icon placement."),
    "button-size": ("Button sizes", "Supports large, medium, and small."),
    "button-disabled": ("Disabled state", "Disable buttons with disabled."),
    "button-loading": ("Loading state", "Display static and click-triggered loading states."),
    "button-multiple": ("Button groups", "Combine buttons and dropdown menus."),
    "button-ghost": ("Ghost buttons", "Buttons with transparent backgrounds."),
    "button-danger": ("Danger buttons", "Styles for dangerous actions."),
    "button-block": ("Block buttons", "Make buttons fill their parent container."),
    "button-gradient": ("Gradient buttons", "Customize buttons with semantic class names."),
    "button-wave": ("Custom button waves", "ConfigProvider and HappyProvider interaction effects."),
    "button-chinese-space": ("Remove Chinese spacing", "Control spacing between two Chinese characters."),
    "button-disabled-background": ("Custom disabled background", "Customize it with component tokens."),
    "button-semantic": ("Custom semantic styles", "Customize root, icon, and content."),
    "button-debounce": (
        "Click debounce",
        "Rapid clicks update n_clicks once after the 500ms debounce period.",
    ),
    "float-button-basic": ("Basic", "The most basic usage; listen to clicks with n_clicks."),
    "float-button-type": ("Type", "Change the FloatButton type with type."),
    "float-button-shape": ("Shape", "Change the FloatButton shape with shape."),
    "float-button-content": (
        "FloatButton with content",
        "Set content when shape='square'; short text is recommended.",
    ),
    "float-button-tooltip": ("Tooltip", "Show a tooltip with tooltip."),
    "float-button-group": ("FloatButton group", "Combine multiple buttons with FloatButtonGroup."),
    "float-button-group-menu": (
        "Menu mode",
        "trigger supports click and hover; open reports the expanded state.",
    ),
    "float-button-controlled": (
        "Controlled mode",
        "Use open with trigger and control it through a Dash callback.",
    ),
    "float-button-placement": (
        "Placement",
        "placement supports top, right, bottom, and left.",
    ),
    "float-button-badge": ("Badge", "Attach a count or dot badge to a FloatButton."),
    "float-button-back-top": (
        "Back to top",
        "Scroll the demo area and use BackTop to return to its top.",
    ),
    "float-button-debounce": (
        "Click debounce",
        "Rapid clicks update n_clicks once after the 500ms debounce period.",
    ),
    "icon-basic": (
        "Basic",
        "Select an icon by name; suffixes identify themes, with rotation and spin support.",
    ),
    "icon-two-tone": (
        "Two-tone icons",
        "Set the primary color, or both primary and secondary colors, with twoToneColor.",
    ),
    "icon-style": (
        "Icon styles",
        "Set size and color with style, and provide an accessible name with ariaLabel.",
    ),
    "icon-iconfont": (
        "Use iconfont.cn",
        "Use icons from an iconfont.cn project with IconFont scriptUrl and type.",
    ),
    "icon-iconfont-multiple": (
        "Multiple iconfont.cn resources",
        "scriptUrl accepts multiple resources; duplicate icons are overridden in resource order.",
    ),
    "typography-basic": ("Basic", "Combine headings, paragraphs, text, and links."),
    "typography-title": ("Title", "Display five heading levels from h1 to h5."),
    "typography-text": ("Text and Link", "Display text states, decorations, and links."),
    "typography-editable": (
        "Editable",
        "Configure edit triggers and synchronize edited text in the browser.",
    ),
    "typography-copyable": (
        "Copyable",
        "Configure copied text, icons, tooltips, and asynchronous text.",
    ),
    "typography-ellipsis": ("Ellipsis", "Ellipsis and tooltips for paragraphs and fixed-width text."),
    "typography-ellipsis-controlled": (
        "Controlled ellipsis",
        "Control expanded state and ellipsis rows with a switch and slider.",
    ),
    "typography-ellipsis-middle": ("Middle ellipsis", "Retain important trailing text with suffix."),
    "typography-suffix": ("Suffix", "Always retain a configured suffix in multiline ellipsis."),
    "typography-table": ("Inside a table", "Compose typography with native table content."),
    "date-picker": ("Picker types", "Switch picker types with picker."),
    "date-format": ("Date formats", "String, list, and function formats."),
    "date-footer": ("Extra footer", "Render extra content with a function reference."),
    "date-locale": ("Global locale", "Simplified Chinese by default; ConfigProvider can override it."),
    "date-range": ("Date ranges", "RangePicker supports the same picker modes."),
    "config-provider-theme-token": (
        "Consume theme tokens",
        "Select the design tokens returned to Dash and observe theme changes through a callback.",
    ),
    "modal": ("Open a Modal with Button", "Control Modal with a clientside callback."),
    "loading": ("Automatic Button loading", "Toggle loading while a callback is running."),
    "browser-action": ("Advanced Button onClick", "Run a browser action directly."),
}

CONTENT_EN = {
    "打开模态框": "Open modal",
    "这是由 Button 触发并通过 Dash 浏览器端回调控制的模态框": (
        "This modal is triggered by Button and controlled by a Dash clientside callback."
    ),
    "基础模态框": "Basic modal",
    "确认": "OK",
    "取消": "Cancel",
    "按钮示例": "Button demo",
    "快速连续点击": "Click rapidly",
    "计算中": "Calculating",
    "下载浏览器端生成的文本": "Download browser-generated text",
    "选择日期": "Select date",
    "选择月份": "Select month",
    "选择周": "Select week",
    "选择年份": "Select year",
    "选择季度": "Select quarter",
    "确定": "OK",
    "额外的页脚内容": "Extra footer content",
    "2026-30周": "2026-30th",
    "2026-31周": "2026-31st",
    "Ellipsis": "Ellipsis",
    "Expanded": "Expanded",
    "Collapsed": "Collapsed",
}

BUTTON_API_DESCRIPTIONS = {
    "children": ("按钮内容", "Button content."),
    "autoInsertSpace": (
        "默认在两个汉字之间插入空格，设置为 False 可关闭",
        "Insert a space between two Chinese characters by default; set False to disable it.",
    ),
    "block": ("使按钮宽度适应父元素宽度", "Fit the button width to its parent."),
    "classNames": (
        "自定义组件内部各语义化结构的 class，支持对象或函数引用",
        "Customize classes for semantic structures with an object or function reference.",
    ),
    "color": (
        "设置按钮颜色；variant='solid' 时默认为 primary。",
        "Set the button color; defaults to primary when variant='solid'.",
    ),
    "danger": (
        "危险按钮的语法糖；同时设置 color 时以 color 为准",
        "Syntactic sugar for a danger button; color takes precedence when provided.",
    ),
    "disabled": ("设置按钮禁用状态", "Set the disabled state of the button."),
    "ghost": (
        "使按钮背景透明，并反转文字和边框颜色",
        "Make the background transparent and invert text and border colors.",
    ),
    "href": ("点击跳转地址；设置后按钮表现为链接", "Redirect URL; when provided, the button behaves like a link."),
    "htmlType": ("设置原生 button 元素的 type 属性", "Set the native type attribute of the button element."),
    "icon": ("设置按钮图标", "Set the button icon."),
    "iconPlacement": ("设置按钮图标的位置", "Set the button icon placement."),
    "iconPosition": (
        "已弃用，请使用 iconPlacement 设置按钮图标位置",
        "Deprecated. Use iconPlacement to set the button icon position.",
    ),
    "loading": (
        "设置按钮加载状态，可配置延迟时间和自定义加载图标",
        "Set the loading state, optionally with a delay and custom loading icon.",
    ),
    "loadingIcon": (
        "设置 ConfigProvider 下所有 Button 的加载图标，仅支持全局配置。",
        "Set the loading icon for Buttons under ConfigProvider; global configuration only.",
    ),
    "shape": ("设置按钮形状", "Set the button shape."),
    "size": ("设置按钮尺寸", "Set the button size."),
    "styles": (
        "自定义组件内部各语义化结构的行内样式，支持对象或函数引用",
        "Customize inline styles for semantic structures with an object or function reference.",
    ),
    "target": (
        "等同于链接的 target 属性，仅在设置 href 时生效",
        "Equivalent to a link target; effective when href is set.",
    ),
    "type": (
        "按钮类型的语法糖；同时设置 variant 和 color 时以后两者为准",
        "Button type shorthand; variant and color take precedence when provided.",
    ),
    "variant": ("设置按钮变体", "Set the button variant."),
    "n_clicks": (
        "按钮被点击的次数，可作为 Dash 回调输入",
        "Number of button clicks; usable as a Dash callback input.",
    ),
    "debounce": (
        "设置点击事件防抖；True 使用 300ms，数值表示自定义毫秒数",
        "Debounce clicks; True uses 300ms, or provide a custom delay in milliseconds.",
    ),
    "onClick": (
        "命名 JavaScript 点击函数引用，函数接收 payload、options 和 context",
        "Named JavaScript click-function reference receiving payload, options, and context.",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

_FLOAT_BUTTON_COMMON_API_DESCRIPTIONS = {
    "children": ("组件内容", "Component content."),
    "classNames": (
        "自定义组件内部各语义化结构的 class",
        "Customize classes for semantic structures inside the component.",
    ),
    "content": ("设置文字等内容", "Set text or other content."),
    "description": ("已弃用，请使用 content", "Deprecated. Use content instead."),
    "tooltip": (
        "设置气泡卡片内容，可传入文本或 Dash 组件",
        "Set tooltip content with text or a Dash component.",
    ),
    "type": ("设置悬浮按钮类型", "Set the FloatButton type."),
    "styles": (
        "自定义组件内部各语义化结构的行内样式",
        "Customize inline styles for semantic structures inside the component.",
    ),
    "href": ("点击跳转地址；设置后按钮表现为链接", "Redirect URL; when set, the button behaves like a link."),
    "target": ("等同于链接的 target 属性，仅在设置 href 时生效", "Link target; effective when href is set."),
    "htmlType": ("设置原生 button 元素的 type 属性", "Set the native button element type."),
    "disabled": ("设置禁用状态", "Set the disabled state."),
    "badge": (
        "为悬浮按钮附加徽标，不支持 status 等相关属性",
        "Attach a badge to the FloatButton; status-related properties are unsupported.",
    ),
    "n_clicks": (
        "组件被点击的次数，可作为 Dash 回调输入",
        "Number of component clicks; usable as a Dash callback input.",
    ),
    "debounce": (
        "设置点击事件防抖；True 使用 300ms，数值表示自定义毫秒数",
        "Debounce clicks; True uses 300ms, or provide a custom delay in milliseconds.",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

FLOAT_BUTTON_API_DESCRIPTIONS = {
    "FloatButton": {
        **_FLOAT_BUTTON_COMMON_API_DESCRIPTIONS,
        "icon": ("设置按钮图标", "Set the button icon."),
        "shape": ("设置按钮形状", "Set the button shape."),
    },
    "FloatButtonGroup": {
        **_FLOAT_BUTTON_COMMON_API_DESCRIPTIONS,
        "open": (
            "菜单是否展开，需要与 trigger 配合使用；可作为 Dash 回调输入或输出",
            "Whether the menu is open; use with trigger and as a Dash callback input or output.",
        ),
        "closeIcon": ("自定义关闭按钮图标", "Customize the close button icon."),
        "placement": (
            "设置菜单弹出方向",
            "Set the menu placement.",
        ),
        "shape": (
            "设置子按钮形状，并覆盖子 FloatButton 自身的 shape",
            "Set the child button shape, overriding each child FloatButton shape.",
        ),
        "trigger": ("设置菜单展开触发方式", "Set the action that opens or closes the menu."),
    },
    "BackTop": {
        **_FLOAT_BUTTON_COMMON_API_DESCRIPTIONS,
        "visibilityHeight": (
            "滚动高度达到此值后显示按钮",
            "Show the button after the scroll height reaches this value.",
        ),
        "target": (
            "用 CSS 选择器指定可滚动区域；默认使用 window",
            "Select the scrollable area with a CSS selector; defaults to window.",
        ),
        "duration": ("返回顶部所需时间，单位为毫秒", "Time to return to the top, in milliseconds."),
        "icon": ("设置按钮图标", "Set the button icon."),
        "shape": ("设置按钮形状", "Set the button shape."),
    },
}

_ICON_COMMON_API_DESCRIPTIONS = {
    "spin": ("是否显示旋转动画，默认为 False", "Whether to animate the icon with a spin; defaults to False."),
    "rotate": ("图标旋转角度", "Icon rotation angle."),
    "ariaLabel": ("图标的可访问名称", "Accessible name for the icon."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
}

ICON_API_DESCRIPTIONS = {
    "Icon": {
        "icon": (
            "完整的 Ant Design 图标名称，名称后缀决定线框、实底或双色主题",
            "Full Ant Design icon name; its suffix selects the outlined, filled, or two-tone theme.",
        ),
        "twoToneColor": (
            "双色图标的主色，或由主色和次色组成的两个颜色",
            "Primary color, or primary and secondary colors, for a two-tone icon.",
        ),
        **_ICON_COMMON_API_DESCRIPTIONS,
    },
    "IconFont": {
        "scriptUrl": (
            "iconfont.cn 项目生成的地址，或按覆盖顺序排列的多个资源地址",
            "URL generated by an iconfont.cn project, or an ordered list of resource URLs.",
        ),
        "extraCommonProps": (
            "应用到所有生成 SVG 图标的附加属性",
            "Extra properties applied to every generated SVG icon.",
        ),
        "type": ("iconfont.cn 项目中定义的图标类型", "Icon type defined by the iconfont.cn project."),
        **_ICON_COMMON_API_DESCRIPTIONS,
    },
}

_TYPOGRAPHY_ROOT_API_DESCRIPTIONS = {
    "children": ("排版内容", "Typography content."),
    "direction": ("文本方向", "Text direction."),
    "component": ("根节点使用的 HTML 元素", "HTML element used for the root node."),
    "classNames": (
        "自定义 root、actions、action 和 textarea 语义结构的 class，支持函数引用",
        "Customize semantic classes for root, actions, action, and textarea; function references are supported.",
    ),
    "styles": (
        "自定义 root、actions、action 和 textarea 语义结构的行内样式，支持函数引用",
        "Customize inline semantic styles for root, actions, action, and textarea; function references are supported.",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether to focus the component when mounted."),
    "prefixCls": ("自定义组件 CSS 类名前缀", "Custom CSS class prefix."),
    "rootClassName": ("根元素附加的 CSS class", "Additional CSS class for the root element."),
}

_TYPOGRAPHY_BLOCK_API_DESCRIPTIONS = {
    **_TYPOGRAPHY_ROOT_API_DESCRIPTIONS,
    "title": ("原生 title 提示文本", "Native title tooltip text."),
    "editable": (
        "设置可编辑状态；对象形式可配置编辑内容、触发方式、图标和函数回调",
        "Set editable state; the object form configures text, triggers, icons, and function callbacks.",
    ),
    "copyable": (
        "设置可复制状态；对象形式可配置复制内容、图标、提示和函数回调",
        "Set copyable state; the object form configures copied text, icons, tooltips, and function callbacks.",
    ),
    "actions": ("设置编辑和复制操作的位置", "Configure placement of edit and copy actions."),
    "type": ("设置文本语义类型", "Set the semantic text type."),
    "disabled": ("设置禁用文本样式", "Set the disabled text style."),
    "ellipsis": (
        "文本溢出时显示省略；对象形式可配置行数、展开、后缀、提示和函数回调",
        "Display ellipsis on overflow; the object form configures rows, expansion, suffix, tooltip, and callbacks.",
    ),
    "code": ("添加代码样式", "Add code styling."),
    "mark": ("添加标记样式", "Add marked styling."),
    "underline": ("添加下划线样式", "Add underline styling."),
    "delete": ("添加删除线样式", "Add deleted styling."),
    "strong": ("添加粗体样式", "Add strong styling."),
    "keyboard": ("添加键盘文本样式", "Add keyboard styling."),
    "italic": ("添加斜体样式", "Add italic styling."),
    "n_clicks": (
        "组件被点击的次数，可作为 Dash 回调输入",
        "Number of component clicks; usable as a Dash callback input.",
    ),
}

TYPOGRAPHY_API_DESCRIPTIONS = {
    "Typography": dict(_TYPOGRAPHY_ROOT_API_DESCRIPTIONS),
    "Title": {
        **{
            key: value for key, value in _TYPOGRAPHY_BLOCK_API_DESCRIPTIONS.items() if key not in {"strong", "keyboard"}
        },
        "level": ("设置标题级别，对应 h1 到 h5", "Set the heading level, corresponding to h1 through h5."),
    },
    "Text": dict(_TYPOGRAPHY_BLOCK_API_DESCRIPTIONS),
    "Paragraph": dict(_TYPOGRAPHY_BLOCK_API_DESCRIPTIONS),
    "Link": {
        **_TYPOGRAPHY_BLOCK_API_DESCRIPTIONS,
        "ellipsis": ("文本溢出时是否显示省略", "Whether to display ellipsis when text overflows."),
        "href": ("链接目标地址", "Link destination URL."),
        "target": ("链接打开位置", "Where to open the linked document."),
        "refresh": (
            "内部导航时是否强制刷新页面",
            "Whether internal navigation should force a full page refresh.",
        ),
    },
}

COMPONENT_API_DESCRIPTIONS = {
    "Button": BUTTON_API_DESCRIPTIONS,
    **FLOAT_BUTTON_API_DESCRIPTIONS,
    **ICON_API_DESCRIPTIONS,
    **TYPOGRAPHY_API_DESCRIPTIONS,
}


def normalize_locale(value) -> str:
    if isinstance(value, dict):
        value = value.get("locale")
    return ENGLISH_LOCALE if value == ENGLISH_LOCALE else DEFAULT_LOCALE


def text(key: str, locale=DEFAULT_LOCALE) -> str:
    return UI_TEXT[normalize_locale(locale)][key]


def category_title(category: str, locale=DEFAULT_LOCALE, chinese_titles=None) -> str:
    if normalize_locale(locale) == ENGLISH_LOCALE:
        return CATEGORY_TITLES_EN[category]
    return chinese_titles[category] if chinese_titles is not None else category


def page_title(page, locale=DEFAULT_LOCALE) -> str:
    if normalize_locale(locale) == ENGLISH_LOCALE:
        return page.title.split(" ", 1)[0]
    return page.title


def demo_text(demo, locale=DEFAULT_LOCALE) -> tuple[str, str]:
    if normalize_locale(locale) == ENGLISH_LOCALE:
        title, description = DEMO_TEXT_EN[demo.id]
    else:
        title, description = demo.title, demo.description
    return title, description.rstrip().rstrip("。.")


def button_api_description(property_name: str, fallback: str, locale=DEFAULT_LOCALE) -> str:
    descriptions = BUTTON_API_DESCRIPTIONS.get(property_name)
    if descriptions is None:
        return fallback
    return descriptions[1] if normalize_locale(locale) == ENGLISH_LOCALE else descriptions[0]


def component_api_description(component_name: str, property_name: str, fallback: str, locale=DEFAULT_LOCALE) -> str:
    descriptions = COMPONENT_API_DESCRIPTIONS.get(component_name, {}).get(property_name)
    if descriptions is None:
        return fallback
    return descriptions[1] if normalize_locale(locale) == ENGLISH_LOCALE else descriptions[0]


def localize_source(source: str, locale=DEFAULT_LOCALE) -> str:
    if normalize_locale(locale) != ENGLISH_LOCALE:
        return source
    for chinese, english in CONTENT_EN.items():
        source = source.replace(chinese, english)
    return source


def localize_component(value, locale=DEFAULT_LOCALE):
    """Translate known user-facing strings in a freshly-created demo tree."""
    if normalize_locale(locale) != ENGLISH_LOCALE:
        return value
    if isinstance(value, str):
        return CONTENT_EN.get(value, value)
    if isinstance(value, list):
        return [localize_component(item, locale) for item in value]
    if isinstance(value, tuple):
        return tuple(localize_component(item, locale) for item in value)
    if isinstance(value, dict):
        return {key: localize_component(item, locale) for key, item in value.items()}
    if isinstance(value, Component):
        for prop_name in value._prop_names:
            if hasattr(value, prop_name):
                setattr(value, prop_name, localize_component(getattr(value, prop_name), locale))
    return value
