"""Internationalization helpers for the documentation application."""

from __future__ import annotations

from dash.development.base_component import Component

DEFAULT_LOCALE = "zh-cn"
ENGLISH_LOCALE = "en-us"

UI_TEXT = {
    "zh-cn": {
        "overview": "概览",
        "overview_requirements": "运行要求",
        "overview_requirements_description": (
            "需要 Python 3.10 或更高版本；Dash 最低版本为 2.0.0，推荐使用 Dash 3.0.3 或更高版本。"
        ),
        "overview_dash_recommended": "推荐 Dash >= 3.0.3",
        "overview_install": "安装",
        "overview_install_description": "从 PyPI 安装 Python 包。组件所需的 JavaScript 和 CSS 资源已包含在包中。",
        "overview_startup_plugin": "推荐搭配",
        "overview_startup_plugin_description": (
            "建议在 Dash 3.0.3 或更高版本中安装 dash-startup-loading-plugin。"
            "它会在 Dash 和 React 完成首屏挂载前显示匹配亮暗主题的全屏加载层，"
            "并在实际内容就绪、异步组件占位符消失后平滑退出，从而减少启动阶段的空白和闪烁。"
        ),
        "overview_startup_plugin_note": (
            "插件通过 Dash Hooks 自动发现，安装后默认无需显式导入，也不需要修改应用布局或回调。"
        ),
        "overview_import": "导入",
        "overview_import_description": "推荐统一使用 dac 别名，后续所有组件均从该命名空间访问。",
        "overview_naming": "组件命名",
        "overview_naming_description": (
            "Ant Design 通过 Input.Search、Typography.Title、Layout.Header 等属性访问子组件，"
            "并通过 createFromIconfontCN 等函数创建特定组件。Dash 的 Python 组件均从 dac 命名空间直接导出，"
            "不模拟 JavaScript 的属性访问或工厂调用。"
        ),
        "overview_naming_note": (
            "导出名称整体采用语义优先规则：语义名称已足够明确时省略父组件前缀，例如 Title、Header 和 Panel；"
            "需要保留基础组件语境时将其置于名称末尾，例如 SearchInput 和 CompactSpace。"
            "InputNumber 是独立组件，保持与 Ant Design 相同的名称。"
        ),
        "overview_naming_map": "Ant Design 与 Dash 命名映射",
        "overview_quick_start": "最小应用",
        "overview_quick_start_description": "以下示例包含组件布局、点击事件和 Dash 回调，可直接保存并运行。",
        "overview_common_patterns": "通用写法",
        "overview_composition": "组合组件",
        "overview_composition_description": "通过 children 组合布局和内容，组件可以直接嵌套。",
        "overview_callbacks": "参与回调",
        "overview_callbacks_description": "使用 n_clicks、value、checked 等组件属性作为 Dash 回调的输入或输出。",
        "overview_global_config": "全局配置",
        "overview_global_config_description": "在应用根节点使用 ConfigProvider 统一设置主题、语言、尺寸和组件级配置。",
        "overview_next_steps": "继续浏览",
        "overview_components_link": "查看 Button 组件",
        "overview_config_link": "查看 ConfigProvider",
        "overview_markdown_link": "查看 Markdown 组件",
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
        "compact_theme": "紧凑主题",
        "happy_theme": "快乐工作特效",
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
        "not_found": "你访问的页面貌似不存在？",
        "back_home": "返回Dash Ant Design首页",
        "document_title": "Dash Ant Design 组件文档",
    },
    "en-us": {
        "overview": "Overview",
        "overview_requirements": "Requirements",
        "overview_requirements_description": (
            "Requires Python 3.10 or later and Dash 2.0.0 or later; Dash 3.0.3 or later is recommended."
        ),
        "overview_dash_recommended": "Recommended Dash >= 3.0.3",
        "overview_install": "Installation",
        "overview_install_description": (
            "Install the Python package from PyPI. Its required JavaScript and CSS assets are included."
        ),
        "overview_startup_plugin": "Recommended companion",
        "overview_startup_plugin_description": (
            "For Dash 3.0.3 or later, we recommend installing dash-startup-loading-plugin. "
            "It displays a full-screen loading overlay that matches the light or dark theme before Dash and React "
            "finish the initial mount, then fades out after real content is ready and async placeholders disappear."
        ),
        "overview_startup_plugin_note": (
            "Dash Hooks discovers the plugin automatically, so the defaults require no explicit import and no changes "
            "to the application layout or callbacks."
        ),
        "overview_import": "Import",
        "overview_import_description": "Use the dac alias consistently and access every component from that namespace.",
        "overview_naming": "Component naming",
        "overview_naming_description": (
            "Ant Design exposes subcomponents through properties such as Input.Search, Typography.Title, and "
            "Layout.Header, and creates some components through functions such as createFromIconfontCN. Dash Python "
            "components are exported directly from the dac namespace without emulating JavaScript property access or "
            "factory calls."
        ),
        "overview_naming_note": (
            "Exports follow a semantic-first convention: omit the parent prefix when the semantic name is already "
            "clear, as with Title, Header, and Panel; otherwise place the base component last, as with SearchInput "
            "and CompactSpace. InputNumber is a standalone component and retains its Ant Design name."
        ),
        "overview_naming_map": "Ant Design to Dash naming map",
        "overview_quick_start": "Minimal application",
        "overview_quick_start_description": (
            "This runnable example includes a component layout, a click event, and a Dash callback."
        ),
        "overview_common_patterns": "Common patterns",
        "overview_composition": "Compose components",
        "overview_composition_description": "Compose layout and content through children; components can be nested directly.",
        "overview_callbacks": "Use callbacks",
        "overview_callbacks_description": (
            "Use component properties such as n_clicks, value, and checked as Dash callback inputs or outputs."
        ),
        "overview_global_config": "Global configuration",
        "overview_global_config_description": (
            "Wrap the app root with ConfigProvider to configure themes, locales, sizes, and components."
        ),
        "overview_next_steps": "Next steps",
        "overview_components_link": "Explore Button",
        "overview_config_link": "Explore ConfigProvider",
        "overview_markdown_link": "Explore Markdown",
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
        "compact_theme": "Compact theme",
        "happy_theme": "Happy Work effect",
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
        "not_found": "The page you visited does not seem to exist.",
        "back_home": "Back to Dash Ant Design home",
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
    "dnd-kit-basic": (
        "Drag and drop",
        "Compose Draggable, Droppable, and DragOverlay inside DragDropProvider.",
    ),
    "dnd-kit-sortable": (
        "Sortable elements",
        "Reorder five list items with dedicated drag handles and observe dragEvent.",
    ),
    "anchor-basic": ("Basic", "The most basic anchor navigation usage."),
    "anchor-horizontal": ("Horizontal Anchor", "Set direction to display horizontal navigation."),
    "anchor-static": ("Static position", "Disable affix and display the static-position indicator."),
    "anchor-on-click": (
        "Custom onClick event",
        "Prevent history updates without interrupting Anchor scrolling, while exposing clickedLink and n_clicks.",
    ),
    "anchor-custom-highlight": (
        "Customize anchor highlight",
        "Choose the highlighted link with a named JavaScript function reference.",
    ),
    "anchor-target-offset": (
        "Set anchor scroll offset",
        "Set the shared offset with targetOffset and override an individual item with item.targetOffset.",
    ),
    "anchor-on-change": (
        "Listen for anchor changes",
        "Observe the current anchor through activeLink and n_changes.",
    ),
    "anchor-replace": (
        "Replace href in history",
        "Update the current history entry with replace instead of adding a new one.",
    ),
    "anchor-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "breadcrumb-basic": ("Basic", "The most basic breadcrumb usage."),
    "breadcrumb-icon": ("With an icon", "Icons can appear in breadcrumb items."),
    "breadcrumb-params": ("With parameters", "Replace route parameters through params."),
    "breadcrumb-separator": ("Separator", "Customize the separator with separator."),
    "breadcrumb-dropdown": ("With a dropdown menu", "A breadcrumb item can contain a dropdown menu."),
    "breadcrumb-separator-item": (
        "Standalone separator",
        "Use type='separator' in items to configure an individual separator.",
    ),
    "breadcrumb-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "breadcrumb-click-state": (
        "Dash click state",
        "Read click state in Dash callbacks through activeKey and n_clicks.",
    ),
    "dropdown-basic": ("Basic", "The most basic dropdown menu."),
    "dropdown-extra": ("Extra node", "A dropdown menu with keyboard shortcuts."),
    "dropdown-placement": ("Placement", "Supports 12 popup placements."),
    "dropdown-arrow": ("Arrow", "Display a dropdown arrow."),
    "dropdown-item": ("Other elements", "Divider and disabled menu items."),
    "dropdown-arrow-center": ("Arrow pointing", "Point the arrow at the center of the target element."),
    "dropdown-trigger": ("Trigger mode", "Change the default hover trigger to click."),
    "dropdown-event": (
        "Click event",
        "Respond to menu-item clicks through activeKey and n_clicks.",
    ),
    "dropdown-button": ("Dropdown button", "Combine buttons with related action menus."),
    "dropdown-custom": ("Custom dropdown", "Extend menu content with popupRender."),
    "dropdown-sub-menu": ("Cascading menu", "Menus can contain multiple levels."),
    "dropdown-controlled": (
        "The way of hiding menu",
        "Control whether item clicks hide the menu through open.",
    ),
    "dropdown-context-menu": ("Context menu", "Open the menu with the right mouse button."),
    "dropdown-loading": ("Loading", "Combine loading buttons with dropdown menus."),
    "dropdown-selectable": (
        "Selectable menu",
        "Enable selectable in menu and listen for selection results through selectedKeys.",
    ),
    "dropdown-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "menu-horizontal": ("Top navigation", "A horizontal top navigation menu."),
    "menu-inline": ("Inline menu", "A vertical, nested inline menu."),
    "menu-inline-collapsed": ("Collapsed inline menu", "Collapse the menu with inlineCollapsed."),
    "menu-tooltip": ("Menu item tooltip", "Configure tooltips for collapsed inline menu items."),
    "menu-single-parent": (
        "Open current parent only",
        "Use openKeys to keep one submenu open at each level.",
    ),
    "menu-vertical": ("Vertical menu", "Display submenus in popup layers."),
    "menu-theme": ("Theme", "Switch between the light and dark menu themes."),
    "menu-submenu-theme": ("Submenu theme", "Set the popup submenu theme independently."),
    "menu-switch-mode": ("Switch menu type", "Switch the menu mode and theme dynamically."),
    "menu-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "menu-custom-popup": ("Custom popup", "Customize submenu popup content with popupRender."),
    "menu-dash-state": (
        "Dash state callbacks",
        "Observe click, selection, and submenu expansion state.",
    ),
    "pagination-basic": ("Basic", "Basic pagination."),
    "pagination-align": ("Align", "Set the pagination alignment."),
    "pagination-more": ("More", "Display more pages."),
    "pagination-changer": ("Changer", "Change the number of items per page."),
    "pagination-jumper": ("Jumper", "Jump directly to a specific page."),
    "pagination-size": ("Size", "Use small or large pagination."),
    "pagination-simple": ("Simple mode", "Use compact pagination mode."),
    "pagination-controlled": ("Controlled", "Control the current page with current."),
    "pagination-total": ("Total number", "Display the total and current range with showTotal."),
    "pagination-all": ("All features", "Display all pagination features."),
    "pagination-item-render": (
        "Previous and next",
        "Customize pagination item content with itemRender.",
    ),
    "pagination-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "pagination-dash-state": (
        "Dash state callbacks",
        "Observe the current page, page size, and their change counters.",
    ),
    "steps-basic": ("Basic", "Set visual styles with variant and control the size with size."),
    "steps-error": ("Error status", "Use status to mark the current step as an error."),
    "steps-vertical": ("Vertical", "Set a vertical step bar with orientation."),
    "steps-clickable": ("Clickable", "Set clickable to allow users to change the current step."),
    "steps-panel": ("Panel Steps", "Display steps with the panel type."),
    "steps-icon": ("With icon", "Set custom icons through each item's icon field."),
    "steps-title-placement": (
        "Title placement and progress",
        "Set title placement with titlePlacement and display progress with percent.",
    ),
    "steps-max-count": ("Maximum visible count", "Collapse extra steps with maxCount."),
    "steps-progress-dot": ("Dot Steps", "Display dot-style steps with type='dot'."),
    "steps-custom-progress-dot": (
        "Custom dot Steps",
        "Customize step dots with a named JavaScript function reference.",
    ),
    "steps-navigation": ("Navigation Steps", "Display steps with the navigation type."),
    "steps-inline": ("Inline Steps", "Display an object's process and current state inside list content."),
    "steps-inline-variant": (
        "Inline style combination",
        "Customize inline step styles and align them with offset.",
    ),
    "steps-style-class": (
        "Custom semantic styles and classes",
        "classNames accepts an object; styles accepts an object or named function reference.",
    ),
    "steps-dash-state": ("Dash state callback", "Observe current and n_changes."),
    "tabs-basic": ("Basic", "Select the first tab by default."),
    "tabs-disabled": ("Disabled", "Disable an individual tab."),
    "tabs-centered": ("Centered", "Center the tab labels."),
    "tabs-icon": ("Icon", "Display icons in tab labels."),
    "tabs-indicator": (
        "Indicator",
        "Customize the indicator width and alignment with indicator.",
    ),
    "tabs-slide": ("Slide", "Scroll horizontally or vertically to accommodate more tabs."),
    "tabs-extra": ("Extra content", "Add extra actions to either side of the tab bar."),
    "tabs-size": ("Size", "Display all three sizes and tab types."),
    "tabs-placement": ("Placement", "Set the tab placement."),
    "tabs-card": ("Card tabs", "Use card tabs at the top of a container."),
    "tabs-editable": ("Add and close tabs", "Dynamically add and close tabs."),
    "tabs-custom-add": (
        "Custom add trigger",
        "Hide the default add button and use a custom trigger.",
    ),
    "tabs-custom-tab-bar": (
        "Custom tab bar",
        "Customize a sticky tab bar with renderTabBar.",
    ),
    "tabs-draggable": (
        "Draggable tabs",
        "Combine Tabs with DndKit sortable elements to reorder tab labels.",
    ),
    "tabs-style-class": (
        "Custom semantic styles and classes",
        "classNames and styles accept objects or named function references.",
    ),
    "tabs-dash-state": (
        "Dash state callback",
        "Observe activeKey, clickedKey, and their change counters.",
    ),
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
    "divider-horizontal": ("Horizontal divider", "Horizontal by default, with an optional dashed style"),
    "divider-with-text": ("Divider with title", "Adjust title placement and semantic styles"),
    "divider-size": ("Divider spacing size", "Horizontal dividers support three spacing sizes"),
    "divider-plain": ("Plain title", "Use plain to display the title with body-text styling"),
    "divider-vertical": ("Vertical divider", "Use orientation or vertical to display a vertical divider"),
    "divider-customize-style": ("Customize style", "Customize line width, color, and height with style"),
    "divider-component-token": ("Component Token", "Customize Divider component tokens with ConfigProvider"),
    "divider-variant": ("Variants", "Display solid, dotted, and dashed variants"),
    "divider-semantic-style": (
        "Custom semantic styles and classes",
        "classNames and styles accept objects and named function references",
    ),
    "flex-basic": ("Basic layout", "Set the main-axis direction with vertical"),
    "flex-align": ("Alignment", "Set alignment along the main axis and cross axis"),
    "flex-gap": ("Gap", "Set item gaps with preset sizes or numeric values"),
    "flex-wrap": ("Wrap", "Allow overflowing items to wrap onto another line"),
    "flex-combination": ("Combination", "Compose Card, image, typography, and button content"),
    "grid-basic": ("Basic grid", "Basic grid layouts from stacked to horizontal"),
    "grid-gutter": ("Grid gutter", "Set horizontal, vertical, and responsive gutters"),
    "grid-offset": ("Column offset", "Use offset to move columns to the right"),
    "grid-sort": ("Grid sort", "Use push and pull to change the visual column order"),
    "grid-flex": ("Layout", "Use justify to arrange columns along the main axis"),
    "grid-flex-align": ("Alignment", "Use align to position columns along the cross axis"),
    "grid-flex-order": ("Order", "Use order and responsive order values to rearrange columns"),
    "grid-flex-stretch": ("Flex stretch", "Use flex for proportional and fixed-width columns"),
    "grid-responsive": ("Responsive layout", "Set the number of grid cells occupied at each breakpoint"),
    "grid-responsive-flex": ("Responsive flex layout", "Set responsive flex percentages at each breakpoint"),
    "grid-responsive-more": ("More responsive properties", "span and offset both accept responsive objects"),
    "grid-playground": ("Grid playground", "Adjust gutters and column count through a Dash callback"),
    "grid-use-breakpoint": (
        "useBreakpoint Hook",
        "GridBreakpoint exposes the current breakpoint state to Dash callbacks",
    ),
    "layout-basic": ("Basic structure", "Typical page layout structures"),
    "layout-top": ("Header-Content-Footer", "The most basic header-content-footer layout"),
    "layout-top-side": ("Header-Sider layout", "A page layout with top navigation and a sidebar"),
    "layout-top-side-full": ("Full-width Header-Sider layout", "A full-width top navigation and sidebar layout"),
    "layout-side": ("Sider layout", "A collapsible two-column layout with a sidebar"),
    "layout-custom-trigger": (
        "Custom trigger",
        "Hide the default trigger with trigger=None and control collapse state yourself",
    ),
    "layout-collapsible-overlay": (
        "Collapsible overlay",
        "Expand the sidebar as an overlay and show a special trigger at collapsedWidth=0",
    ),
    "layout-responsive": (
        "Responsive layout",
        "Collapse at a breakpoint and expose responsive state to Dash callbacks",
    ),
    "layout-fixed-header": ("Fixed Header", "Keep the Header fixed while its content scrolls"),
    "layout-fixed-sider": ("Fixed Sider", "Keep the Sider fixed while its content scrolls"),
    "masonry-basic": ("Basic", "Set the column count and gutter"),
    "masonry-responsive": ("Responsive", "Configure columns and gutters by breakpoint"),
    "masonry-image": ("Images", "Relayout items after images load"),
    "masonry-dynamic": (
        "Dynamic items",
        "Partially add and remove items with Dash callbacks while displaying layout and n_layout_changes",
    ),
    "masonry-style-class": (
        "Custom semantic styles and classes",
        "classNames and styles accept objects and named function references",
    ),
    "space-base": ("Basic", "Keep a consistent gap between adjacent components"),
    "space-vertical": ("Vertical space", "Use orientation to arrange items vertically"),
    "space-size": ("Space size", "Set spacing dynamically with presets or a number"),
    "space-align": ("Alignment", "Configure vertical alignment for inline elements"),
    "space-wrap": ("Wrap", "Wrap items when horizontal space is insufficient"),
    "space-separator": ("Separator", "Insert content between adjacent items with separator"),
    "space-compact": ("Compact controls", "Merge form-control borders and compose controls with AddonSpace"),
    "space-compact-buttons": ("Compact buttons", "Connect a group of buttons"),
    "space-compact-vertical": ("Vertical compact layout", "Connect different button types vertically"),
    "space-style-class": (
        "Custom semantic styles and classes",
        "classNames and styles accept objects and named function references",
    ),
    "splitter-basic": ("Basic", "Set panel sizes with defaultSize, min, and max"),
    "splitter-control": ("Controlled mode", "Synchronize sizes and resizable state through Dash callbacks"),
    "splitter-vertical": ("Vertical", "Split two panels vertically"),
    "splitter-collapsible": ("Collapsible", "Configure collapse controls and animation"),
    "splitter-collapsible-icon": ("Collapsible icon visibility", "Configure when collapse icons are displayed"),
    "splitter-multiple": ("Multiple panels", "Place multiple panels in one Splitter"),
    "splitter-group": ("Nested splitters", "Combine horizontal and vertical Splitters"),
    "splitter-lazy": ("Lazy mode", "Delay panel updates while dragging"),
    "splitter-customize": ("Customize", "Customize the drag bar with component tokens, icons, and styles"),
    "splitter-style-class": (
        "Custom semantic styles and classes",
        "styles accepts objects and named function references",
    ),
    "splitter-reset": ("Double-click to reset", "Restore default panel sizes by double-clicking a drag bar"),
    "splitter-events": ("Dash callbacks", "Read sizes, collapsed state, and resize event counters"),
    "date-picker": ("Picker types", "Switch picker types with picker."),
    "date-format": ("Date formats", "String, list, and function formats."),
    "date-footer": ("Extra footer", "Render extra content with a function reference."),
    "date-locale": ("Global locale", "Simplified Chinese by default; ConfigProvider can override it."),
    "date-range": ("Date ranges", "RangePicker supports the same picker modes."),
    "config-provider-locale": ("Locale", "Set one locale for all child components."),
    "config-provider-direction": ("Direction", "Set the layout direction for child components."),
    "config-provider-size": (
        "Component size",
        "Set component size and disabled state for child components.",
    ),
    "config-provider-theme": (
        "Theme",
        "Customize Design Tokens, component tokens, and component algorithms.",
    ),
    "config-provider-wave": (
        "Custom wave",
        "Configure the default wave, custom browser effects, and HappyProvider.",
    ),
    "config-provider-theme-token": (
        "Consume theme tokens",
        "Select the design tokens returned to Dash and observe theme changes through a callback.",
    ),
    "modal": ("Open a Modal with Button", "Control Modal with a clientside callback."),
    "loading": ("Automatic Button loading", "Toggle loading while a callback is running."),
    "browser-action": ("Advanced Button onClick", "Run a browser action directly."),
    "markdown-basic": ("Basic usage", "Render headings, lists, tables, and code blocks."),
    "markdown-theme": ("Theme switching", "Switch between the built-in light and dark theme styles."),
    "markdown-streaming-syntax": (
        "Streaming syntax handling",
        "Render custom placeholders for incomplete Markdown syntax.",
    ),
    "markdown-sse": (
        "SSE streaming",
        "Receive server-sent events with EventSource and continuously update Markdown in the browser.",
    ),
}

CONTENT_EN = {
    """# Markdown 示例

`Markdown` 支持常用 Markdown 语法，并会对原始 HTML 进行安全处理。

## 功能

- 标题、列表和引用
- **粗体**、*斜体*与行内代码
- 表格和代码块

| 组件 | 用途 |
| --- | --- |
| Markdown | 渲染文档内容 |
| EventSource | 接收 SSE 流 |

```python
dac.Markdown(content="# Hello")
```
""": """# Markdown example

`Markdown` supports common Markdown syntax and safely handles raw HTML.

## Features

- Headings, lists, and blockquotes
- **bold**, *italic*, and inline code
- Tables and code blocks

| Component | Purpose |
| --- | --- |
| Markdown | Render document content |
| EventSource | Receive an SSE stream |

```python
dac.Markdown(content="# Hello")
```
""",
    """# 主题演示

用于演示 **主题切换** 与 `CSS 变量` 自定义。

- 统一字体与颜色
- 统一间距与边框
- 统一链接与引用风格

> 通过覆盖变量即可快速定制外观。

| Token | 用途 |
| --- | --- |
| --primary-color | 链接/主色 |
| --text-color | 正文文字 |
""": """# Theme demo

Used to show **theme switching** and `CSS variable` customization.

- Keep typography and color consistent
- Keep spacing and borders consistent
- Keep link and quote styles consistent

> Override variables to customize appearance quickly.

| Token | Usage |
| --- | --- |
| --primary-color | Link/primary color |
| --text-color | Body text |
""",
    "打开模态框": "Open modal",
    "这是由 Button 触发并通过 Dash 浏览器端回调控制的模态框": (
        "This modal is triggered by Button and controlled by a Dash clientside callback."
    ),
    "基础模态框": "Basic modal",
    "确认": "OK",
    "取消": "Cancel",
    "处理中": "Processing",
    "按钮示例": "Button demo",
    "快速连续点击": "Click rapidly",
    "计算中": "Calculating",
    "下载浏览器端生成的文本": "Download browser-generated text",
    "开始": "Start",
    "亮色": "Light",
    "暗色": "Dark",
    "混合语法": "Mixed syntax",
    "链接": "Link",
    "图片": "Image",
    "表格": "Table",
    "强调": "Emphasis",
    "行内代码": "Inline code",
    "Markdown 源码": "Markdown source",
    "渲染结果": "Rendered output",
    "拖动我": "Drag me",
    "拖动源": "Drag source",
    "拖动排序": "Drag to sort",
    "排序项 ": "Item ",
    "放置区 ": "Drop zone ",
    "放置区 A": "Drop zone A",
    "放置区 B": "Drop zone B",
    "放置区 C": "Drop zone C",
    "重新渲染": "Re-render",
    "点击按钮开始接收流式 Markdown 内容。": "Click the button to start receiving streaming Markdown.",
    "/markdown-sse?locale=zh-cn": "/markdown-sse?locale=en-us",
    "Markdown 示例": "Markdown example",
    "支持常用 Markdown 语法，并会对原始 HTML 进行安全处理": (
        "supports common Markdown syntax and safely handles raw HTML"
    ),
    "功能": "Features",
    "标题、列表和引用": "Headings, lists, and blockquotes",
    "粗体": "bold",
    "斜体": "italic",
    "与行内代码": "and inline code",
    "表格和代码块": "Tables and code blocks",
    "组件": "Components",
    "用途": "Purpose",
    "渲染文档内容": "Render document content",
    "接收 SSE 流": "Receive an SSE stream",
    "SSE 流式 Markdown": "SSE streaming Markdown",
    "内容由 `EventSource` 逐块接收，并实时传递给 `Markdown`。": (
        "Content is received chunk by chunk by `EventSource` and passed to `Markdown` in real time."
    ),
    "实时内容": "Live content",
    "第一段已经到达": "The first chunk has arrived",
    "第二段正在渲染": "The second chunk is rendering",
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
    "选择主轴对齐方式：": "Select justify:",
    "选择交叉轴对齐方式：": "Select align:",
    "水平间隔（px）：": "Horizontal Gutter (px): ",
    "垂直间隔（px）：": "Vertical Gutter (px): ",
    "水平间隔": "Horizontal",
    "响应式间隔": "Responsive",
    "垂直间隔": "Vertical",
    "字符串间隔": "Gutter (string)",
    "子元素左对齐": "Sub-element align left",
    "子元素居中对齐": "Sub-element align center",
    "子元素右对齐": "Sub-element align right",
    "子元素两端对齐": "Sub-element space between",
    "子元素环绕对齐": "Sub-element space around",
    "子元素均匀对齐": "Sub-element space evenly",
    "顶部对齐": "Align Top",
    "垂直居中": "Align Middle",
    "底部对齐": "Align Bottom",
    "百分比列": "Percentage columns",
    "填充剩余空间": "Fill rest",
    "原始 Flex 样式": "Raw flex style",
    "自动填充且不换行": "Auto with no-wrap",
    "列 1": "Column 1",
    "列 2": "Column 2",
    "列 3": "Column 3",
    "列 4": "Column 4",
    "列": "Column",
    "列数：": "Column Count:",
    "另一行：": "Another Row:",
    "调整浏览器窗口大小以更新当前生效的断点": ("Resize the browser window to update active breakpoints"),
    "首页": "Home",
    "应用中心": "Application Center",
    "应用列表": "Application List",
    "当前应用": "An Application",
    "Ant Design": "Ant Design",
    "通用": "General",
    "布局": "Layout",
    "导航": "Navigation",
    "位置": "Location",
    "一级页面": "First-level page",
    "二级页面": "Second-level page",
    "面包屑": "Breadcrumb",
    "列表": "List",
    "应用": "App",
    "用户": "User",
    "复制 Git 地址": "copy git url",
    "杭州市西湖区": "Xihu District, Hangzhou",
    "请选择地址": "Select Address",
    "请输入内容": "input here",
    "输入内容": "input content",
    "另一个输入框": "another input",
    "父节点 1-0": "parent 1-0",
    "父节点 1-1": "parent 1-1",
    "父节点 1": "parent 1",
    "叶节点 1": "leaf1",
    "叶节点 2": "leaf2",
    "叶节点 3": "leaf3",
    "选项 1-1": "Option1-1",
    "选项 1-2": "Option1-2",
    "选项 2-1": "Option2-1",
    "选项 2-2": "Option2-2",
    "选项 1": "Option1",
    "选项 2": "Option2",
    "浙江": "Zhejiang",
    "江苏": "Jiangsu",
    "杭州": "Hangzhou",
    "西湖": "West Lake",
    "南京": "Nanjing",
    "中华门": "Zhong Hua Men",
    "提交": "Submit",
    "搜索": "Search",
    "介于": "Between",
    "排除": "Except",
    "最小值": "Minimum",
    "最大值": "Maximum",
    "注册": "Sign Up",
    "登录": "Sign In",
    "邮箱": "Email",
    "文本 1": "text 1",
    "文本 2": "text 2",
    "请选择": "Please select",
    "组合按钮": "Button",
    "第一面板": "First",
    "第二面板": "Second",
    "第三面板": "Third",
    "面板 1": "Panel 1",
    "面板 2": "Panel 2",
    "面板 3": "Panel 3",
    "左侧": "Left",
    "顶部": "Top",
    "底部": "Bottom",
    "启用": "Enabled",
    "禁用": "Disabled",
    "重置": "Reset",
    "自动": "Auto",
    "是": "True",
    "否": "False",
    "显示折叠图标：": "ShowCollapsibleIcon: ",
    "点击确认": "Click to confirm",
    "确定执行此操作吗？": "Are you sure?",
    "从左到右": "Left to right",
    "从右到左": "Right to left",
    "后退": "Backward",
    "前进": "Forward",
    "小": "Small",
    "中": "Medium",
    "大": "Large",
    "选项": "Option",
    "主题色": "Primary color",
    "圆角": "Border radius",
    "第一部分": "Part 1",
    "第二部分": "Part 2",
    "第三部分": "Part 3",
    "基本": "Basic",
    "静态位置": "Static position",
    "横向 Anchor": "Horizontal Anchor",
    "固定顶部区域": "Fixed top block",
    "尚未点击": "Not clicked yet",
    "当前未选择": "Nothing selected",
    "当前选择：": "Selected: ",
    "鼠标移入": "Hover me",
    "点击打开": "Click me",
    "鼠标移入并点击菜单项": "Hover me, click a menu item",
    "危险操作": "A danger item",
    "我的账户": "My Account",
    "个人资料": "Profile",
    "账单": "Billing",
    "设置": "Settings",
    "点击我": "Click me!",
    "分组标题": "Group title",
    "子菜单": "Submenu",
    "禁用的子菜单": "Disabled submenu",
    "多级菜单": "Cascading menu",
    "点击后不关闭菜单": "Clicking me will not close the menu.",
    "点击后仍不关闭菜单": "Clicking me will not close the menu either.",
    "点击后关闭菜单": "Clicking me will close the menu.",
    "在此处点击鼠标右键": "Right click here",
    "提交并继续": "Submit and continue",
    "可选择菜单": "Selectable",
    "对象样式": "Object Style",
    "函数样式": "Function Style",
    "导航一": "Navigation One",
    "导航二": "Navigation Two",
    "导航三": "Navigation Three",
    "导航四 - 链接": "Navigation Four - Link",
    "导航三 - 子菜单": "Navigation Three - Submenu",
    "项目一": "Item 1",
    "项目二": "Item 2",
    "选项一": "Option 1",
    "选项二": "Option 2",
    "选项三": "Option 3",
    "选项四": "Option 4",
    "选项五": "Option 5",
    "选项六": "Option 6",
    "选项七": "Option 7",
    "选项八": "Option 8",
    "选项九": "Option 9",
    "选项十": "Option 10",
    "选项十一": "Option 11",
    "选项十二": "Option 12",
    "选项十三": "Option 13",
    "选项十四": "Option 14",
    "分组": "Group",
    "提示开启": "Tooltip On",
    "提示关闭": "Tooltip Off",
    "深色": "Dark",
    "浅色": "Light",
    "切换菜单类型": "Change Mode",
    "切换主题": "Change Theme",
    "快速开始": "Getting Started",
    "快速了解基础用法": "Quick start guide and learn the basics",
    "浏览组件库": "Explore the component library",
    "模板": "Templates",
    "可直接使用的模板设计": "Ready-to-use template designs",
    "资源": "Resources",
    "博客": "Blog",
    "查看最新文章": "Read the latest updates and articles",
    "社区": "Community",
    "加入开发者社区": "Join the developer community",
    "小尺寸": "Small",
    "大尺寸": "Large",
    "总计": "Total",
    "条数据": "items",
    "上一页": "Previous",
    "下一页": "Next",
    "点击：": "Clicked: ",
    "选择：": "Selected: ",
    "展开：": "Open: ",
    "退出登录": "Logout",
    "Button 独立算法": "Button algorithm",
    "按钮": "Button",
    "内嵌": "Inset",
    "抖动": "Shake",
    "快乐工作": "Happy Work",
}

ANCHOR_API_DESCRIPTIONS = {
    "offsetTop": ("计算滚动位置时距离顶部的偏移量", "Top offset used when calculating scroll position."),
    "bounds": ("锚点区域边界", "Bounding distance of the anchor area."),
    "affix": (
        "是否固定 Anchor，或配置 Affix 包裹层",
        "Whether to affix the Anchor, or configuration for its Affix wrapper.",
    ),
    "showInkInFixed": (
        "affix=False 时是否显示指示器",
        "Whether to show the indicator when affix=False.",
    ),
    "targetOffset": (
        "锚点滚动偏移量；默认与 offsetTop 相同",
        "Anchor scroll offset; defaults to offsetTop.",
    ),
    "items": (
        "锚点数据配置，支持递归 children、组件标题和单项 targetOffset",
        "Anchor items supporting recursive children, component titles, and per-item targetOffset.",
    ),
    "direction": ("导航方向", "Navigation direction."),
    "replace": (
        "是否替换浏览器历史记录中的 href，而不是新增记录",
        "Whether to replace the href in browser history instead of pushing a new entry.",
    ),
    "getCurrentAnchor": (
        "自定义高亮锚点的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to customize the highlighted anchor.",
    ),
    "onClick": (
        "锚点点击事件的命名 JavaScript 函数引用",
        "Named JavaScript function reference invoked when an anchor is clicked.",
    ),
    "onChange": (
        "当前锚点变化事件的命名 JavaScript 函数引用",
        "Named JavaScript function reference invoked when the active anchor changes.",
    ),
    "classNames": (
        "自定义 root、item、itemTitle 和 indicator 语义结构的 class，支持函数引用",
        "Customize root, item, itemTitle, and indicator semantic classes; function references are supported.",
    ),
    "styles": (
        "自定义 root、item、itemTitle 和 indicator 语义结构的行内样式，支持函数引用",
        "Customize root, item, itemTitle, and indicator semantic inline styles; function references are supported.",
    ),
    "clickedLink": ("最近点击的锚点 href", "Href of the most recently clicked anchor."),
    "activeLink": ("当前高亮锚点的 href", "Href of the currently highlighted anchor."),
    "n_clicks": ("锚点链接点击次数", "Number of anchor-link clicks."),
    "n_changes": ("当前高亮锚点变化次数", "Number of active-anchor changes."),
    "targetContainer": (
        "滚动容器的 CSS 选择器，默认使用 window",
        "CSS selector for the scroll container; defaults to window.",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

BREADCRUMB_API_DESCRIPTIONS = {
    "children": ("组件内容", "Component content."),
    "params": ("用于替换路由参数的键值映射", "Key-value mapping used to replace route parameters."),
    "items": (
        "面包屑项目配置，由 RouteItemType 与 SeparatorType 组成",
        "Breadcrumb item configuration containing RouteItemType and SeparatorType entries.",
    ),
    "routes": (
        "旧版路由配置，已弃用，推荐使用 items",
        "Legacy route configuration; deprecated in favor of items.",
    ),
    "itemRender": (
        "自定义路由项目渲染的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to render route items.",
    ),
    "separator": ("自定义分隔符", "Custom separator."),
    "dropdownIcon": ("自定义下拉箭头图标", "Custom dropdown arrow icon."),
    "classNames": (
        "自定义 root、item 和 separator 语义结构的 class，支持函数引用",
        "Customize root, item, and separator semantic classes; function references are supported.",
    ),
    "styles": (
        "自定义 root、item 和 separator 语义结构的行内样式，支持函数引用",
        "Customize root, item, and separator semantic inline styles; function references are supported.",
    ),
    "activeKey": ("最近点击的面包屑或菜单项 key", "Key of the most recently clicked breadcrumb or menu item."),
    "n_clicks": ("面包屑及其菜单项的点击次数", "Number of breadcrumb and menu-item clicks."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

_MENU_COMMON_API_DESCRIPTIONS = {
    "children": ("组件内容", "Component content."),
    "title": ("组件标题内容", "Component title content."),
    "classNames": (
        "自定义组件语义结构的 class，支持对象或命名函数引用",
        "Customize semantic classes with an object or named function reference.",
    ),
    "styles": (
        "自定义组件语义结构的行内样式，支持对象或命名函数引用",
        "Customize semantic inline styles with an object or named function reference.",
    ),
    "disabled": ("是否禁用组件", "Whether the component is disabled."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

MENU_API_DESCRIPTIONS = {
    "Menu": {
        "children": (
            "兼容 MenuItem、SubMenu 等子组件写法的内容",
            "Content for the legacy MenuItem/SubMenu children form.",
        ),
        "theme": ("菜单主题颜色", "Menu color theme."),
        "inlineIndent": ("inline 模式下每一级菜单的缩进宽度", "Indent for each menu level in inline mode."),
        "items": (
            "菜单项数据，由 MenuItemType、SubMenuType、MenuItemGroupType 和 MenuDividerType 组成",
            "Menu item data containing MenuItemType, SubMenuType, MenuItemGroupType, and MenuDividerType entries.",
        ),
        "disabled": ("是否禁用整个菜单", "Whether the entire menu is disabled."),
        "classNames": (
            "自定义 Menu 语义结构的 class，支持对象或命名函数引用",
            "Customize Menu semantic classes with an object or named function reference.",
        ),
        "styles": (
            "自定义 Menu 语义结构的行内样式，支持对象或命名函数引用",
            "Customize Menu semantic inline styles with an object or named function reference.",
        ),
        "direction": ("菜单文字方向", "Menu text direction."),
        "mode": ("菜单类型：垂直、水平或内嵌", "Menu mode: vertical, horizontal, or inline."),
        "inlineCollapsed": ("inline 模式下菜单是否收起", "Whether the menu is collapsed in inline mode."),
        "defaultOpenKeys": ("初始展开的子菜单 key", "Initially opened submenu keys."),
        "openKeys": (
            "当前展开的子菜单 key，同时作为 Dash 回调输入或输出",
            "Currently opened submenu keys, also usable as a Dash callback input or output.",
        ),
        "activeKey": (
            "最近点击的菜单项 key，由 Dash 组件更新",
            "Key of the most recently clicked item, updated by the Dash component.",
        ),
        "defaultActiveFirst": ("是否默认激活第一个菜单项", "Whether to activate the first item by default."),
        "selectable": ("是否允许选择菜单项", "Whether menu items can be selected."),
        "multiple": ("是否允许多选", "Whether multiple items can be selected."),
        "defaultSelectedKeys": ("初始选中的菜单项 key", "Initially selected menu item keys."),
        "selectedKeys": (
            "当前选中的菜单项 key，同时作为 Dash 回调输入或输出",
            "Currently selected menu item keys, also usable as a Dash callback input or output.",
        ),
        "motion": ("菜单动画配置", "Menu motion configuration."),
        "defaultMotions": ("不同菜单模式的默认动画配置", "Default motion configuration for each menu mode."),
        "subMenuOpenDelay": ("鼠标进入后打开子菜单的延迟秒数", "Delay in seconds before opening a submenu."),
        "subMenuCloseDelay": ("鼠标离开后关闭子菜单的延迟秒数", "Delay in seconds before closing a submenu."),
        "forceSubMenuRender": (
            "是否在展示前将子菜单渲染进 DOM",
            "Whether to render submenus into the DOM before display.",
        ),
        "triggerSubMenuAction": ("展开或关闭子菜单的触发行为", "Action that opens or closes a submenu."),
        "builtinPlacements": ("弹出子菜单的底层位置配置", "Low-level popup submenu placement configuration."),
        "itemIcon": ("自定义菜单项图标或命名函数引用", "Custom item icon or named function reference."),
        "expandIcon": ("自定义展开图标或命名函数引用", "Custom expand icon or named function reference."),
        "overflowedIndicator": (
            "水平空间不足时的省略图标",
            "Overflow indicator used when horizontal space is insufficient.",
        ),
        "disabledOverflow": (
            "是否禁用水平菜单的自适应溢出",
            "Whether responsive overflow is disabled for horizontal menus.",
        ),
        "tooltip": (
            "inline 菜单收起时的 MenuItem 悬浮提示配置",
            "Tooltip configuration for collapsed inline menu items.",
        ),
        "onClick": (
            "菜单项点击时调用的命名 JavaScript 函数引用",
            "Named JavaScript function reference invoked when an item is clicked.",
        ),
        "onSelect": (
            "选择菜单项时调用的命名 JavaScript 函数引用",
            "Named JavaScript function reference invoked when an item is selected.",
        ),
        "onDeselect": (
            "取消选择菜单项时调用的命名 JavaScript 函数引用",
            "Named JavaScript function reference invoked when an item is deselected.",
        ),
        "onOpenChange": (
            "子菜单展开状态变化时调用的命名 JavaScript 函数引用",
            "Named JavaScript function reference invoked when submenu open keys change.",
        ),
        "popupRender": (
            "自定义子菜单弹出框的命名 JavaScript 函数引用",
            "Named JavaScript function reference used to customize submenu popups.",
        ),
        "popupContainer": (
            "子菜单弹出层容器的 CSS 选择器",
            "CSS selector for the submenu popup container.",
        ),
        "n_selects": ("菜单选择状态变化次数", "Number of menu selection changes."),
        "n_open_changes": ("子菜单展开状态变化次数", "Number of submenu open-state changes."),
        "n_clicks": ("菜单项点击次数", "Number of menu item clicks."),
        **{
            key: value
            for key, value in _MENU_COMMON_API_DESCRIPTIONS.items()
            if key not in {"children", "title", "disabled", "classNames", "styles"}
        },
    },
    "MenuItem": {
        "eventKey": (
            "children 写法中菜单项的选择 key；items 写法请使用 key",
            "Selection key in the children form; use key in the items form.",
        ),
        "icon": ("菜单项图标", "Menu item icon."),
        "extra": ("菜单项尾部附加内容", "Trailing menu item content."),
        "danger": ("是否展示危险状态样式", "Whether to use the danger style."),
        **_MENU_COMMON_API_DESCRIPTIONS,
    },
    "MenuDivider": {
        "dashed": ("是否使用虚线", "Whether to use a dashed line."),
        **_MENU_COMMON_API_DESCRIPTIONS,
    },
    "MenuItemGroup": {
        **_MENU_COMMON_API_DESCRIPTIONS,
    },
    "SubMenu": {
        "eventKey": (
            "children 写法中子菜单的选择 key；items 写法请使用 key",
            "Submenu key in the children form; use key in the items form.",
        ),
        "icon": ("子菜单图标", "Submenu icon."),
        "extra": ("子菜单尾部附加内容", "Trailing submenu content."),
        "danger": ("是否展示危险状态样式", "Whether to use the danger style."),
        **_MENU_COMMON_API_DESCRIPTIONS,
    },
}

DROP_DOWN_API_DESCRIPTIONS = {
    "children": ("下拉菜单的触发元素", "Trigger element for the dropdown."),
    "arrow": (
        "是否显示下拉箭头，或配置箭头指向目标中心",
        "Whether to show an arrow, or configure it to point at the target center.",
    ),
    "autoAdjustOverflow": (
        "下拉框被遮挡时是否自动调整位置",
        "Whether to adjust placement automatically when the popup is off-screen.",
    ),
    "autoFocus": ("打开后是否聚焦弹出层中的元素", "Whether to focus an element in the popup after opening."),
    "activeKey": ("最近点击的菜单项 key", "Key of the most recently clicked menu item."),
    "disabled": ("是否禁用下拉菜单", "Whether the dropdown is disabled."),
    "destroyOnHidden": ("隐藏后是否销毁下拉菜单", "Whether to destroy the dropdown after it is hidden."),
    "popupRender": (
        "声明式扩展菜单内容及其样式",
        "Declaratively extend menu content and its styles.",
    ),
    "trigger": (
        "触发下拉菜单的行为；移动端不支持 hover",
        "Actions that trigger the dropdown; hover is unsupported on touchscreens.",
    ),
    "menu": ("下拉菜单配置", "Dropdown menu configuration."),
    "classNames": (
        "自定义 root、item、itemTitle、itemIcon 和 itemContent 的 class，支持函数引用",
        "Customize root, item, itemTitle, itemIcon, and itemContent classes; function references are supported.",
    ),
    "styles": (
        "自定义 root、item、itemTitle、itemIcon 和 itemContent 的行内样式，支持函数引用",
        "Customize root, item, itemTitle, itemIcon, and itemContent inline styles; function references are supported.",
    ),
    "open": ("下拉菜单是否显示", "Whether the dropdown is open."),
    "onOpenChange": (
        "显示状态变化时调用的命名 JavaScript 函数引用",
        "Named JavaScript function reference invoked when the open state changes.",
    ),
    "openChangeSource": (
        "最近一次显示状态变化的来源",
        "Source of the most recent open-state change.",
    ),
    "n_open_changes": ("显示状态变化次数", "Number of open-state changes."),
    "align": ("下拉菜单对齐配置", "Dropdown alignment configuration."),
    "transitionName": ("下拉菜单过渡动画名称", "Dropdown transition name."),
    "placement": ("下拉菜单弹出位置", "Dropdown popup placement."),
    "overlayClassName": (
        "已弃用的下拉根元素 class，请使用 classNames.root",
        "Deprecated dropdown root class; use classNames.root.",
    ),
    "overlayStyle": (
        "已弃用的下拉根元素样式，请使用 styles.root",
        "Deprecated dropdown root styles; use styles.root.",
    ),
    "popupContainer": (
        "下拉菜单渲染容器的 CSS 选择器",
        "CSS selector for the dropdown popup container.",
    ),
    "selectedKeys": ("当前选中的菜单项 key", "Currently selected menu item keys."),
    "forceRender": ("是否预先渲染下拉菜单", "Whether to render the dropdown popup in advance."),
    "mouseEnterDelay": ("鼠标移入后打开的延迟秒数", "Delay in seconds before opening on mouse enter."),
    "mouseLeaveDelay": ("鼠标移出后关闭的延迟秒数", "Delay in seconds before closing on mouse leave."),
    "openClassName": ("打开时附加到触发元素的 CSS class", "CSS class added to the trigger while open."),
    "n_clicks": ("菜单项点击次数", "Number of menu-item clicks."),
    "n_selects": ("菜单选择变化次数", "Number of menu selection changes."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("触发元素包裹层的 CSS 行内样式", "Inline CSS styles for the trigger wrapper."),
    "className": ("触发元素包裹层的 CSS class", "CSS class for the trigger wrapper."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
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

DIVIDER_API_DESCRIPTIONS = {
    "children": ("嵌套的标题", "The wrapped title."),
    "classNames": (
        "自定义 root、rail 和 content 语义结构的 class，支持对象或命名函数引用",
        "Customize root, rail, and content semantic classes with an object or named function reference.",
    ),
    "dashed": ("是否显示虚线", "Whether the line is dashed."),
    "orientation": ("水平或垂直方向", "Horizontal or vertical orientation."),
    "orientationMargin": (
        "已弃用；标题与最近边框之间的距离，请改用 styles.content.margin",
        "Deprecated; margin between the title and nearest rail. Use styles.content.margin instead.",
    ),
    "plain": ("标题文字是否使用普通正文样式", "Whether the title uses plain body-text styling."),
    "styles": (
        "自定义 root、rail 和 content 语义结构的行内样式，支持对象或命名函数引用",
        "Customize root, rail, and content semantic inline styles with an object or named function reference.",
    ),
    "size": ("间距大小，仅对水平分割线有效", "Spacing size, only valid for horizontal dividers."),
    "titlePlacement": ("分割线标题的位置", "Placement of the divider title."),
    "type": ("已弃用；水平或垂直方向，请改用 orientation", "Deprecated; direction type. Use orientation instead."),
    "variant": ("实线、点线或虚线变体", "Solid, dotted, or dashed line variant."),
    "vertical": (
        "是否垂直；与 orientation 同时设置时以 orientation 为准",
        "Whether the divider is vertical; orientation takes precedence when both are set.",
    ),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

FLEX_API_DESCRIPTIONS = {
    "children": ("弹性布局容器中的元素", "Flex items rendered inside the container."),
    "vertical": ("flex 主轴方向是否垂直", "Whether the flex main axis is vertical."),
    "orientation": ("主轴方向类型", "Main-axis orientation."),
    "wrap": ("元素单行显示还是多行显示", "Whether items stay on one line or wrap onto multiple lines."),
    "justify": ("元素在主轴方向上的对齐方式", "Alignment along the main axis."),
    "align": ("元素在交叉轴方向上的对齐方式", "Alignment along the cross axis."),
    "flex": ("应用于容器的 CSS flex 简写属性", "CSS flex shorthand applied to the container."),
    "gap": ("元素之间的间隙，支持预设尺寸或 CSS 间隙值", "Gap between items using a preset or CSS value."),
    "component": ("根节点使用的 HTML 元素类型", "HTML element type used for the root node."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

_GRID_COMMON_API_DESCRIPTIONS = {
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
}

GRID_API_DESCRIPTIONS = {
    "Row": {
        "children": ("栅格行内的列", "Grid columns rendered inside the row."),
        "align": ("垂直对齐方式，支持按断点配置", "Vertical alignment, optionally configured per breakpoint."),
        "gutter": (
            "栅格间隔，可使用数值、CSS 字符串、响应式对象或水平与垂直间隔数组",
            "Grid spacing as a value, CSS string, responsive object, or horizontal and vertical pair.",
        ),
        "justify": ("水平排列方式，支持按断点配置", "Horizontal arrangement, optionally configured per breakpoint."),
        "wrap": ("是否自动换行", "Whether columns automatically wrap onto another row."),
        **_GRID_COMMON_API_DESCRIPTIONS,
        "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
        "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
        "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
    },
    "Col": {
        "children": ("栅格列中的内容", "Content rendered inside the grid column."),
        "flex": ("flex 布局属性", "Flex layout style."),
        "offset": ("栅格左侧的间隔格数", "Number of cells to offset from the left."),
        "order": ("栅格顺序", "Grid order."),
        "pull": ("栅格向左移动格数", "Number of cells to move to the left."),
        "push": ("栅格向右移动格数", "Number of cells to move to the right."),
        "span": ("栅格占位格数，为 0 时隐藏", "Number of grid cells to occupy; 0 hides the column."),
        "xs": ("窗口宽度小于 576px 时的响应式配置", "Responsive configuration below 576px."),
        "sm": ("窗口宽度至少 576px 时的响应式配置", "Responsive configuration at least 576px wide."),
        "md": ("窗口宽度至少 768px 时的响应式配置", "Responsive configuration at least 768px wide."),
        "lg": ("窗口宽度至少 992px 时的响应式配置", "Responsive configuration at least 992px wide."),
        "xl": ("窗口宽度至少 1200px 时的响应式配置", "Responsive configuration at least 1200px wide."),
        "xxl": ("窗口宽度至少 1600px 时的响应式配置", "Responsive configuration at least 1600px wide."),
        "xxxl": ("窗口宽度至少 1920px 时的响应式配置", "Responsive configuration at least 1920px wide."),
        **_GRID_COMMON_API_DESCRIPTIONS,
        "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
        "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
        "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
    },
    "GridBreakpoint": {
        "refreshOnChange": ("断点变化时是否刷新状态", "Whether to refresh state when breakpoints change."),
        "screens": ("当前所有断点的匹配状态", "Current match state for every breakpoint."),
        "activeBreakpoints": ("当前生效的断点名称", "Names of the currently active breakpoints."),
        "n_changes": ("响应式状态变化次数，可作为 Dash 回调输入", "Number of responsive-state changes."),
        **_GRID_COMMON_API_DESCRIPTIONS,
    },
}

_LAYOUT_COMMON_API_DESCRIPTIONS = {
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("根元素的 CSS 行内样式", "Inline CSS styles for the root element."),
    "className": ("根元素的 CSS class", "CSS class for the root element."),
    "autoFocus": ("组件挂载时是否自动获得焦点", "Whether the component receives focus when mounted."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

_LAYOUT_SECTION_API_DESCRIPTIONS = {
    "children": ("布局区域中的内容", "Content rendered inside the layout section."),
    **_LAYOUT_COMMON_API_DESCRIPTIONS,
}

LAYOUT_API_DESCRIPTIONS = {
    "Layout": {
        "children": ("布局容器中的内容", "Content rendered inside the layout container."),
        "hasSider": (
            "表示子元素中包含 Sider，一般无需指定；可用于服务端渲染时避免样式闪动",
            "Whether the layout contains a Sider. Usually inferred automatically; useful for avoiding SSR style flicker.",
        ),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
    "Header": _LAYOUT_SECTION_API_DESCRIPTIONS,
    "Content": _LAYOUT_SECTION_API_DESCRIPTIONS,
    "Footer": _LAYOUT_SECTION_API_DESCRIPTIONS,
    "Sider": {
        "children": ("侧边栏中的内容", "Content rendered inside the sidebar."),
        "breakpoint": ("触发响应式布局的断点", "Responsive collapse breakpoint."),
        "classNames": (
            "自定义 root 和 body 语义结构的 class，支持对象或命名函数引用",
            "Classes for the root and body semantic elements, supplied as an object or named function reference.",
        ),
        "collapsed": ("当前收起状态", "Current collapsed state."),
        "collapsedWidth": ("收缩宽度，设置为 0 会出现特殊触发器", "Collapsed width; 0 displays a special trigger."),
        "collapsible": ("是否可收起", "Whether the sidebar can be collapsed."),
        "defaultCollapsed": ("是否默认收起", "Initial collapsed state."),
        "reverseArrow": (
            "侧边栏位于右侧时翻转折叠箭头方向",
            "Reverse the trigger arrow when the sidebar is on the right.",
        ),
        "styles": (
            "自定义 root 和 body 语义结构的行内样式，支持对象或命名函数引用",
            "Inline styles for the root and body semantic elements, supplied as an object or named function reference.",
        ),
        "theme": ("侧边栏主题颜色", "Color theme of the sidebar."),
        "trigger": ("自定义触发器，设置为 None 时隐藏触发器", "Custom trigger; set to None to hide it."),
        "width": ("侧边栏宽度", "Width of the sidebar."),
        "zeroWidthTriggerStyle": (
            "collapsedWidth 为 0 时特殊触发器的样式",
            "Styles for the special trigger displayed at collapsedWidth=0.",
        ),
        "breakpointBroken": (
            "当前是否已触发响应式断点，供 Dash 回调读取",
            "Whether the responsive breakpoint is currently broken; readable by Dash callbacks.",
        ),
        "collapseType": (
            "最近一次折叠由点击触发器或响应式断点触发",
            "Whether the latest collapse came from the trigger click or responsive breakpoint.",
        ),
        "n_collapses": ("折叠状态变化次数", "Number of collapsed-state changes."),
        "n_breakpoints": ("响应式断点状态变化次数", "Number of responsive breakpoint changes."),
        "persistence": ("是否及以何标识持久化 collapsed", "Whether and under which key to persist collapsed."),
        "persisted_props": ("需要持久化的属性，默认为 collapsed", "Properties to persist; defaults to collapsed."),
        "persistence_type": ("持久化存储类型", "Persistence storage type."),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
}

MASONRY_API_DESCRIPTIONS = {
    "Masonry": {
        "children": ("瀑布流项目内容", "Masonry item content."),
        "items": (
            "结构化项目列表；children 优先于 itemRender",
            "Structured item list; children takes precedence over itemRender.",
        ),
        "itemRender": ("使用命名 JavaScript 函数渲染项目", "Render items with a named JavaScript function."),
        "columns": ("列数，支持响应式断点对象", "Column count, optionally configured by breakpoint."),
        "gutter": (
            "项目间距，支持数值、响应式对象或水平与垂直间距列表",
            "Item gap as a number, responsive object, or horizontal and vertical pair.",
        ),
        "fresh": ("是否禁用项目高度缓存并始终重新测量", "Whether to disable item-height caching and always remeasure."),
        "classNames": (
            "自定义 root 和 item 语义结构的 class，支持函数引用",
            "Customize root and item semantic classes; function references are supported.",
        ),
        "styles": (
            "自定义 root 和 item 语义结构的行内样式，支持函数引用",
            "Customize root and item semantic inline styles; function references are supported.",
        ),
        "layout": (
            "当前项目的列布局，可作为 Dash 回调输入",
            "Current item column layout, usable as a Dash callback input.",
        ),
        "n_layout_changes": ("布局变化次数", "Number of layout changes."),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
    "MasonryItem": {
        "children": (
            "自定义展示内容，优先于 itemRender",
            "Custom display content; takes precedence over itemRender.",
        ),
        "column": ("项目所属列", "Column to which the item is assigned."),
        "data": (
            "传递给 itemRender 的自定义 JSON 可序列化数据",
            "Custom JSON-serializable data passed to itemRender.",
        ),
        "height": ("缓存的项目高度", "Cached item height."),
        **_GRID_COMMON_API_DESCRIPTIONS,
    },
}

SPACE_API_DESCRIPTIONS = {
    "Space": {
        "children": ("需要保持间距的元素", "Items separated by a consistent gap."),
        "size": (
            "间距大小，支持预设值、数值或水平与垂直间距列表",
            "Gap size as a preset, number, or horizontal and vertical pair.",
        ),
        "vertical": ("是否垂直排列；orientation 优先", "Whether to arrange vertically; orientation takes precedence."),
        "direction": ("已弃用，请使用 orientation", "Deprecated. Use orientation instead."),
        "orientation": ("排列方向", "Layout orientation."),
        "align": ("交叉轴对齐方式", "Cross-axis alignment."),
        "split": ("已弃用，请使用 separator", "Deprecated. Use separator instead."),
        "separator": ("相邻项目之间的分隔内容", "Content inserted between adjacent items."),
        "wrap": ("是否自动换行", "Whether items wrap automatically."),
        "classNames": (
            "自定义 root、item 和 separator 的 class，支持函数引用",
            "Customize root, item, and separator classes; function references are supported.",
        ),
        "styles": (
            "自定义 root、item 和 separator 的行内样式，支持函数引用",
            "Customize root, item, and separator inline styles; function references are supported.",
        ),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
    "CompactSpace": {
        "children": ("紧凑连接的控件", "Controls connected in a compact group."),
        "block": ("是否占满父元素宽度", "Whether to fill the parent width."),
        "direction": ("已弃用，请使用 orientation", "Deprecated. Use orientation instead."),
        "orientation": ("紧凑布局方向", "Compact layout orientation."),
        "vertical": ("是否垂直排列；orientation 优先", "Whether to arrange vertically; orientation takes precedence."),
        "size": ("紧凑控件尺寸", "Size of compact controls."),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
    "AddonSpace": {
        "children": ("紧凑布局中的附加内容", "Addon content inside a compact group."),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
}

SPLITTER_API_DESCRIPTIONS = {
    "Splitter": {
        "children": ("仅支持 Panel 子组件", "Panel children only."),
        "layout": ("已弃用，请使用 orientation", "Deprecated. Use orientation instead."),
        "orientation": ("分隔方向", "Split orientation."),
        "vertical": ("是否垂直分隔；orientation 优先", "Whether to split vertically; orientation takes precedence."),
        "draggerIcon": ("自定义拖拽条图标；设为 None 可隐藏", "Custom drag-bar icon; set None to hide it."),
        "collapsible": ("统一配置面板折叠按钮、图标和动画", "Configure panel collapse controls, icons, and motion."),
        "collapsibleIcon": ("已弃用，请使用 collapsible.icon", "Deprecated. Use collapsible.icon instead."),
        "destroyOnHidden": ("折叠时是否卸载隐藏面板内容", "Whether to unmount hidden panel content when collapsed."),
        "lazy": ("拖动时是否延迟更新面板尺寸", "Whether to defer panel-size updates while dragging."),
        "sizes": (
            "受控面板尺寸列表，同时作为 Dash 回调输入",
            "Controlled panel sizes, also usable as a Dash callback input.",
        ),
        "collapsed": ("当前各面板折叠状态", "Current collapsed state of each panel."),
        "draggerDoubleClickIndex": ("最近双击的拖拽条索引", "Index of the most recently double-clicked drag bar."),
        "n_resizes": ("尺寸变化次数", "Number of resize changes."),
        "n_collapses": ("折叠状态变化次数", "Number of collapse-state changes."),
        "n_dragger_double_clicks": ("拖拽条双击次数", "Number of drag-bar double-clicks."),
        "classNames": (
            "自定义 root、panel 和 dragger 的 class，支持函数引用",
            "Customize root, panel, and dragger classes; function references are supported.",
        ),
        "styles": (
            "自定义 root、panel 和 dragger 的行内样式，支持函数引用",
            "Customize root, panel, and dragger inline styles; function references are supported.",
        ),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
    "Panel": {
        "children": ("面板内容", "Panel content."),
        "min": ("面板最小尺寸", "Minimum panel size."),
        "max": ("面板最大尺寸", "Maximum panel size."),
        "size": ("受控面板尺寸", "Controlled panel size."),
        "collapsible": (
            "是否允许折叠及折叠按钮配置",
            "Whether the panel is collapsible and its collapse-control configuration.",
        ),
        "resizable": ("是否允许拖拽调整尺寸", "Whether the panel can be resized."),
        "defaultSize": ("面板初始尺寸", "Initial panel size."),
        "destroyOnHidden": ("折叠时是否卸载面板内容", "Whether to unmount panel content when collapsed."),
        **_LAYOUT_COMMON_API_DESCRIPTIONS,
    },
}

_CONFIG_PROVIDER_COMPONENT_CONFIGS = (
    "alert",
    "affix",
    "anchor",
    "app",
    "avatar",
    "badge",
    "borderBeam",
    "breadcrumb",
    "button",
    "calendar",
    "card",
    "cardMeta",
    "carousel",
    "cascader",
    "checkbox",
    "collapse",
    "colorPicker",
    "datePicker",
    "descriptions",
    "divider",
    "drawer",
    "dropdown",
    "empty",
    "flex",
    "floatButton",
    "floatButtonGroup",
    "form",
    "image",
    "input",
    "inputNumber",
    "inputPassword",
    "inputSearch",
    "otp",
    "layout",
    "list",
    "masonry",
    "mentions",
    "menu",
    "message",
    "modal",
    "notification",
    "pagination",
    "popconfirm",
    "popover",
    "progress",
    "qrcode",
    "radio",
    "rangePicker",
    "rate",
    "result",
    "ribbon",
    "segmented",
    "select",
    "skeleton",
    "slider",
    "space",
    "spin",
    "splitter",
    "statistic",
    "steps",
    "switch",
    "table",
    "tabs",
    "tag",
    "textArea",
    "timePicker",
    "timeline",
    "tooltip",
    "tour",
    "transfer",
    "tree",
    "treeSelect",
    "typography",
    "upload",
    "watermark",
)

CONFIG_PROVIDER_API_DESCRIPTIONS = {
    "children": ("应用全局配置的子组件", "Child components receiving the global configuration."),
    "prefixCls": ("设置统一的 CSS 类名前缀", "Set the global CSS class prefix."),
    "iconPrefixCls": ("设置图标 CSS 类名前缀", "Set the icon CSS class prefix."),
    "locale": ("设置语言包；Dash 额外支持常用语言名称", "Set the locale; Dash also accepts common locale names."),
    "direction": ("设置布局方向", "Set the layout direction."),
    "theme": (
        "设置主题；algorithm 使用 default、dark、compact 名称或名称列表",
        "Set the theme; algorithm accepts default, dark, compact, or a list of these names.",
    ),
    "componentSize": ("统一设置子组件尺寸", "Set the size of child components."),
    "componentDisabled": ("统一设置子组件禁用状态", "Set the disabled state of child components."),
    "variant": ("统一设置数据录入组件的形态变体", "Set the variant of data-entry components."),
    "virtual": ("设置为 False 时关闭虚拟滚动", "Disable virtual scrolling when set to False."),
    "popupMatchSelectWidth": (
        "设置弹层与触发元素同宽；False 同时关闭虚拟滚动",
        "Match popup width to its trigger; False also disables virtual scrolling.",
    ),
    "popupOverflow": (
        "设置弹层相对视口或滚动区域的展示逻辑",
        "Set popup behavior relative to the viewport or scroll area.",
    ),
    "csp": ("设置 Content Security Policy nonce", "Set the Content Security Policy nonce."),
    "getTargetContainer": (
        "返回 Affix、Anchor 滚动容器的命名函数引用",
        "Named function reference returning the Affix and Anchor target container.",
    ),
    "getPopupContainer": (
        "返回弹层渲染容器的命名函数引用",
        "Named function reference returning the popup container.",
    ),
    "renderEmpty": ("渲染空状态的命名函数引用", "Named function reference rendering empty states."),
    "warning": ("设置开发环境警告级别", "Configure development warning behavior."),
    "autoInsertSpaceInButton": (
        "已弃用，请使用 button.autoInsertSpace",
        "Deprecated. Use button.autoInsertSpace.",
    ),
    "dropdownMatchSelectWidth": (
        "已弃用，请使用 popupMatchSelectWidth",
        "Deprecated. Use popupMatchSelectWidth.",
    ),
    "wave": ("设置组件交互波纹效果", "Configure component interaction wave effects."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "persistence": ("是否持久化 theme 属性", "Whether to persist the theme property."),
    "persisted_props": ("需要持久化的属性，默认为 theme", "Properties to persist; defaults to theme."),
    "persistence_type": ("持久化存储类型", "Persistence storage type."),
    **{
        name: (f"设置 {name} 组件的全局配置", f"Set global configuration for {name}.")
        for name in _CONFIG_PROVIDER_COMPONENT_CONFIGS
    },
}

MARKDOWN_API_DESCRIPTIONS = {
    "children": ("Markdown 内容，作为 content 的别名", "Markdown content; an alias for content."),
    "content": ("需要渲染的 Markdown 内容", "Markdown content to render."),
    "components": (
        "自定义 HTML 标签对应的渲染组件，支持标签名或命名函数引用",
        "Custom renderers for HTML tags, provided as tag names or named function references.",
    ),
    "streaming": ("流式渲染配置", "Streaming rendering configuration."),
    "config": (
        "Marked 配置；嵌套 JavaScript 函数使用命名函数引用",
        "Marked configuration; nested JavaScript functions use named function references.",
    ),
    "rootClassName": ("设置 Markdown 根元素的附加 class", "Set an additional class on the Markdown root."),
    "className": ("设置 Markdown 根元素的 class", "Set the class on the Markdown root."),
    "paragraphTag": ("设置段落使用的 HTML 标签，默认为 p", "Set the HTML tag used for paragraphs; defaults to p."),
    "style": ("设置 Markdown 根元素的行内样式", "Set inline styles on the Markdown root."),
    "prefixCls": ("设置 CSS 类名前缀", "Set the CSS class name prefix."),
    "openLinksInNewTab": (
        "是否在新浏览器标签页中打开链接，默认为 False",
        "Whether to open links in a new browser tab; defaults to False.",
    ),
    "dompurifyConfig": (
        "设置渲染 HTML 时使用的 DOMPurify 清理配置",
        "Set the DOMPurify sanitization configuration used when rendering HTML.",
    ),
    "protectCustomTagNewlines": (
        "是否保留自定义标签内由空行形成的段落换行，默认为 False",
        "Whether to preserve blank-line paragraph breaks inside custom tags; defaults to False.",
    ),
    "disableCustomTagBlockMarkdown": (
        "是否禁用自定义标签内的块级 Markdown 解析，默认为 False",
        "Whether to disable block Markdown parsing inside custom tags; defaults to False.",
    ),
    "escapeRawHtml": (
        "是否转义原始 HTML 并将其显示为文本，默认为 False",
        "Whether to escape raw HTML and display it as text; defaults to False.",
    ),
    "debug": (
        "是否显示 XMarkdown 调试面板，默认为 False",
        "Whether to show the XMarkdown debug panel; defaults to False.",
    ),
    "disableDefaultStyles": (
        "禁用全部或指定标签的内置样式，默认为 False",
        "Disable built-in styles for all or selected tags; defaults to False.",
    ),
    "ariaLabel": ("设置 Dash 包裹元素的无障碍标签", "Set the accessible label on the Dash wrapper element."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
}

PAGINATION_API_DESCRIPTIONS = {
    "current": (
        "当前页码，同时作为 Dash 回调输入或输出",
        "Current page number, also usable as a Dash callback input or output.",
    ),
    "defaultCurrent": ("初始页码", "Initial page number."),
    "pageSize": (
        "每页条目数，同时作为 Dash 回调输入或输出",
        "Number of items per page, also usable as a Dash callback input or output.",
    ),
    "defaultPageSize": ("初始每页条目数", "Initial number of items per page."),
    "total": ("数据总数", "Total number of data items."),
    "totalBoundaryShowSizeChanger": (
        "当 total 大于该值时，showSizeChanger 默认为 True",
        "Threshold above which showSizeChanger defaults to True.",
    ),
    "disabled": ("是否禁用分页器", "Whether pagination is disabled."),
    "hideOnSinglePage": ("只有一页时是否隐藏分页器", "Whether to hide pagination on a single page."),
    "showLessItems": ("是否显示较少的页码按钮", "Whether to show fewer page buttons."),
    "showQuickJumper": (
        "是否显示快速跳转，或配置跳转按钮",
        "Whether to show quick jump controls, or configure the go button.",
    ),
    "showSizeChanger": (
        "是否显示每页条目数选择器，或配置 Select 属性",
        "Whether to show the page-size selector, or configure its Select properties.",
    ),
    "pageSizeOptions": ("可选的每页条目数", "Available page sizes."),
    "itemRender": (
        "自定义页项内容的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to customize pagination items.",
    ),
    "showTotal": (
        "显示数据总量和当前范围的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to display the total and current range.",
    ),
    "simple": ("是否使用简洁分页模式", "Whether to use compact pagination mode."),
    "size": ("分页器尺寸", "Pagination size."),
    "responsive": ("未指定 size 时是否根据屏幕宽度自动调整", "Whether to adapt to screen width when size is unset."),
    "showTitle": ("是否显示原生页码提示", "Whether to show native page title tooltips."),
    "align": ("分页器的水平对齐方式", "Horizontal pagination alignment."),
    "classNames": (
        "自定义 root 和 item 语义结构的 class，支持对象或函数引用",
        "Customize root and item semantic classes with an object or function reference.",
    ),
    "styles": (
        "自定义 root 和 item 语义结构的行内样式，支持对象或函数引用",
        "Customize root and item semantic inline styles with an object or function reference.",
    ),
    "n_changes": ("页码或每页条目数变化次数", "Number of page or page-size changes."),
    "n_page_size_changes": ("每页条目数变化次数", "Number of page-size changes."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("分页器根元素的行内样式", "Inline styles for the pagination root."),
    "className": ("分页器根元素的 CSS class", "CSS class for the pagination root."),
    "autoFocus": ("挂载后是否自动获取焦点", "Whether to receive focus after mounting."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

STEPS_API_DESCRIPTIONS = {
    "clickable": (
        "是否允许点击步骤切换 current，默认为 False",
        "Whether clicking a step changes current; defaults to False.",
    ),
    "items": ("步骤项配置数组", "Step item configuration array."),
    "current": (
        "当前步骤索引，从 0 开始，同时作为 Dash 回调输入或输出",
        "Current zero-based step index, also usable as a Dash callback input or output.",
    ),
    "initial": ("起始序号，从 0 开始", "Initial step number, starting from 0."),
    "status": ("当前步骤状态", "Status of the current step."),
    "percent": ("当前 process 步骤的进度百分比", "Progress percentage of the current process step."),
    "type": ("步骤条类型", "Step-bar type."),
    "variant": ("步骤条样式变体", "Visual variant of the step bar."),
    "size": ("步骤条尺寸", "Step-bar size."),
    "orientation": ("步骤条方向", "Step-bar orientation."),
    "direction": (
        "步骤条方向的旧版属性，请使用 orientation",
        "Deprecated step-bar direction property; use orientation.",
    ),
    "titlePlacement": ("标题与内容的放置方向", "Placement direction for titles and content."),
    "labelPlacement": (
        "标题放置位置的旧版属性，请使用 titlePlacement",
        "Deprecated title-placement property; use titlePlacement.",
    ),
    "progressDot": (
        "旧版点状步骤配置；支持布尔值或命名 JavaScript 函数引用，请优先使用 type='dot'",
        "Legacy dot-step configuration accepting a boolean or named JavaScript function reference; prefer type='dot'.",
    ),
    "iconRender": (
        "自定义步骤图标的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to customize step icons.",
    ),
    "responsive": ("小屏幕下是否自动切换为竖直方向", "Whether to switch to vertical orientation on small screens."),
    "ellipsis": ("是否折叠溢出的步骤标题", "Whether to collapse overflowing step titles."),
    "maxCount": ("最大可见步骤项数量，至少为 3", "Maximum number of visible step items, with a minimum of 3."),
    "offset": ("内联模式下的起始偏移量", "Starting offset used in inline mode."),
    "classNames": (
        "自定义 Steps 语义结构的 class，支持对象或函数引用",
        "Customize Steps semantic classes with an object or function reference.",
    ),
    "styles": (
        "自定义 Steps 语义结构的行内样式，支持对象或函数引用",
        "Customize Steps semantic inline styles with an object or function reference.",
    ),
    "n_changes": ("当前步骤变化次数", "Number of current-step changes."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("步骤条根元素的行内样式", "Inline styles for the Steps root."),
    "className": ("步骤条根元素的 CSS class", "CSS class for the Steps root."),
    "autoFocus": ("挂载后是否自动获取焦点", "Whether to receive focus after mounting."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

TABS_API_DESCRIPTIONS = {
    "children": (
        "旧版 TabPane 子组件内容，新代码请使用 items",
        "Legacy TabPane child content; use items for new code.",
    ),
    "items": ("页签配置数组", "Tab item configuration array."),
    "activeKey": (
        "当前激活页签的 key，同时作为 Dash 回调输入或输出",
        "Key of the active tab, also usable as a Dash callback input or output.",
    ),
    "defaultActiveKey": ("初始激活页签的 key", "Key of the initially active tab."),
    "type": ("页签样式类型", "Visual tab type."),
    "size": ("页签尺寸", "Tab size."),
    "centered": ("是否居中展示页签", "Whether to center the tab labels."),
    "tabPlacement": ("页签的逻辑位置", "Logical placement of the tab bar."),
    "tabPosition": (
        "页签物理位置的旧版属性，请使用 tabPlacement",
        "Deprecated physical tab-position property; use tabPlacement.",
    ),
    "animated": ("是否启用指示条或内容切换动画", "Whether to animate the indicator or tab panels."),
    "destroyOnHidden": ("隐藏页签时是否销毁内容", "Whether to destroy tab content when hidden."),
    "destroyInactiveTabPane": (
        "销毁隐藏页签的旧版属性，请使用 destroyOnHidden",
        "Deprecated hidden-tab cleanup property; use destroyOnHidden.",
    ),
    "tabBarExtraContent": (
        "页签栏附加内容，支持单个组件或 left/right 插槽",
        "Extra tab-bar content, as one component or left/right slots.",
    ),
    "tabBarGutter": ("页签之间的间距", "Gap between tab labels."),
    "tabBarStyle": ("页签栏的行内样式", "Inline styles for the tab bar."),
    "addIcon": ("可编辑页签的新增图标", "Add icon for editable tabs."),
    "removeIcon": ("可编辑页签的删除图标", "Remove icon for editable tabs."),
    "moreIcon": ("折叠菜单的直接图标配置", "Direct icon configuration for the overflow menu."),
    "more": ("折叠菜单属性", "Overflow-menu properties."),
    "hideAdd": ("是否隐藏可编辑页签的新增按钮", "Whether to hide the editable-tab add button."),
    "indicator": (
        "指示条宽度与对齐配置，size 支持命名函数引用",
        "Indicator width and alignment; size accepts a named function reference.",
    ),
    "renderTabBar": (
        "自定义页签栏的命名 JavaScript 函数引用",
        "Named JavaScript function reference used to customize the tab bar.",
    ),
    "popupClassName": (
        "折叠菜单类名的旧版属性，请使用 classNames.popup.root",
        "Deprecated overflow popup class; use classNames.popup.root.",
    ),
    "classNames": (
        "自定义 Tabs 语义结构的 class，支持对象或函数引用",
        "Customize Tabs semantic classes with an object or function reference.",
    ),
    "styles": (
        "自定义 Tabs 语义结构的行内样式，支持对象或函数引用",
        "Customize Tabs semantic inline styles with an object or function reference.",
    ),
    "n_changes": ("激活页签变化次数", "Number of active-tab changes."),
    "clickedKey": ("最近点击的页签 key", "Key of the most recently clicked tab."),
    "n_clicks": ("页签点击次数", "Number of tab clicks."),
    "editAction": ("最近的新增或删除操作", "Most recent add or remove action."),
    "editedKey": ("最近删除的页签 key", "Key of the most recently removed tab."),
    "n_edits": ("新增或删除页签的操作次数", "Number of add or remove actions."),
    "scrollDirection": ("最近一次页签栏滚动方向", "Most recent tab-bar scroll direction."),
    "n_scrolls": ("页签栏滚动事件次数", "Number of tab-bar scroll events."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("React 渲染列表时使用的唯一标识", "Unique identifier used by React when rendering lists."),
    "style": ("Tabs 根元素的行内样式", "Inline styles for the Tabs root."),
    "className": ("Tabs 根元素的 CSS class", "CSS class for the Tabs root."),
    "autoFocus": ("挂载后是否自动获取焦点", "Whether to receive focus after mounting."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

TAB_PANE_API_DESCRIPTIONS = {
    "tab": ("页签标题内容", "Tab label content."),
    "icon": ("页签标题图标", "Icon rendered before the tab label."),
    "forceRender": ("隐藏时是否仍提前渲染内容", "Whether to render content before activation."),
    "destroyOnHidden": ("隐藏页签时是否销毁内容", "Whether to destroy tab content when hidden."),
    "closable": ("是否显示关闭按钮", "Whether to show the close button."),
    "closeIcon": ("自定义关闭图标", "Custom close icon."),
    "children": ("页签内容", "Tab content."),
    "title": ("原生 title 属性", "Native title attribute."),
    "classNames": ("语义结构类名", "Semantic element class names."),
    "styles": ("语义结构行内样式", "Semantic element inline styles."),
    "disabled": ("是否禁用页签", "Whether the tab is disabled."),
    "id": ("用于 Dash 回调识别组件的唯一 ID", "Unique ID used to identify the component in Dash callbacks."),
    "key": ("页签唯一标识", "Unique tab identifier."),
    "style": ("页签内容的行内样式", "Inline styles for tab content."),
    "className": ("页签内容的 CSS class", "CSS class for tab content."),
    "autoFocus": ("挂载后是否自动获取焦点", "Whether to receive focus after mounting."),
    "prefixCls": ("设置组件 CSS 类名前缀", "Set the component CSS class prefix."),
    "rootClassName": ("设置根元素附加 CSS class", "Set an additional CSS class on the root element."),
}

COMPONENT_API_DESCRIPTIONS = {
    "Anchor": ANCHOR_API_DESCRIPTIONS,
    "Breadcrumb": BREADCRUMB_API_DESCRIPTIONS,
    "Dropdown": DROP_DOWN_API_DESCRIPTIONS,
    **MENU_API_DESCRIPTIONS,
    "Pagination": PAGINATION_API_DESCRIPTIONS,
    "Steps": STEPS_API_DESCRIPTIONS,
    "Tabs": TABS_API_DESCRIPTIONS,
    "TabPane": TAB_PANE_API_DESCRIPTIONS,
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
    "ConfigProvider": CONFIG_PROVIDER_API_DESCRIPTIONS,
    "Markdown": MARKDOWN_API_DESCRIPTIONS,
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
    for chinese, english in sorted(CONTENT_EN.items(), key=lambda item: len(item[0]), reverse=True):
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
