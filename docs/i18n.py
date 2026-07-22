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
        "search_short": "搜索组件、示例、API",
        "search_tooltip": "搜索（Ctrl/Cmd + K）",
        "search_placeholder": "搜索组件、示例或 API",
        "search_title": "搜索文档",
        "search_empty": "没有找到匹配结果",
        "light_theme": "亮色主题",
        "dark_theme": "暗色主题",
        "language_tooltip": "中文 / English",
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
        "search_short": "Search components",
        "search_tooltip": "Search (Ctrl/Cmd + K)",
        "search_placeholder": "Search components, demos, or APIs",
        "search_title": "Search documentation",
        "search_empty": "No matching results found",
        "light_theme": "Light theme",
        "dark_theme": "Dark theme",
        "language_tooltip": "English / 中文",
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
    "date-picker": ("Picker types", "Switch picker types with picker."),
    "date-format": ("Date formats", "String, list, and function formats."),
    "date-footer": ("Extra footer", "Render extra content with a function reference."),
    "date-locale": ("Global locale", "Simplified Chinese by default; ConfigProvider can override it."),
    "date-range": ("Date ranges", "RangePicker supports the same picker modes."),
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

COMPONENT_API_DESCRIPTIONS = {
    "Button": BUTTON_API_DESCRIPTIONS,
    **FLOAT_BUTTON_API_DESCRIPTIONS,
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
        return DEMO_TEXT_EN[demo.id]
    return demo.title, demo.description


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
