"""Component documentation catalog.

Every generated Dash export must belong to exactly one primary documentation
page. Compound exports are intentionally grouped with the component users
reach for first, matching the Ant Design documentation structure.
"""

from __future__ import annotations

from dataclasses import dataclass

from dash_antd_components.Icon import IconName


@dataclass(frozen=True)
class PageSpec:
    key: str
    title: str
    category: str
    order: int
    icon: IconName
    components: tuple[str, ...]
    subgroup: str | None = None


CATEGORY_TITLES = {
    "general": "通用",
    "layout": "布局",
    "navigation": "导航",
    "data-entry": "数据录入",
    "data-display": "数据展示",
    "feedback": "反馈",
    "other": "其他",
    "extensions": "扩展组件",
}

CATEGORY_ICONS: dict[str, IconName] = {
    "general": "profile-outlined",
    "layout": "layout-outlined",
    "navigation": "compass-outlined",
    "data-entry": "form-outlined",
    "data-display": "fund-projection-screen-outlined",
    "feedback": "notification-outlined",
    "other": "setting-outlined",
    "extensions": "api-outlined",
}


def page(key, title, category, order, components, icon: IconName = "appstore-outlined", subgroup=None):
    return PageSpec(key, title, category, order, icon, tuple(components), subgroup)


PAGES = (
    page("button", "Button 按钮", "general", 10, ["Button"], "control-outlined"),
    page(
        "float-button",
        "FloatButton 悬浮按钮",
        "general",
        20,
        ["FloatButton", "FloatButtonGroup", "BackTop"],
        "radius-setting-outlined",
    ),
    page(
        "icon",
        "Icon 图标",
        "general",
        30,
        ["Icon", "IconFont"],
        "smile-outlined",
    ),
    page(
        "typography",
        "Typography 排版",
        "general",
        40,
        ["Typography", "Title", "Text", "Paragraph", "Link"],
        "font-size-outlined",
    ),
    page("divider", "Divider 分割线", "layout", 10, ["Divider"]),
    page("flex", "Flex 弹性布局", "layout", 20, ["Flex"]),
    page("grid", "Grid 栅格", "layout", 30, ["Row", "Col", "GridBreakpoint"]),
    page("layout", "Layout 布局", "layout", 40, ["Layout", "Header", "Sider", "Content", "Footer"]),
    page("masonry", "Masonry 瀑布流", "layout", 50, ["Masonry"]),
    page("space", "Space 间距", "layout", 60, ["Space", "CompactSpace", "AddonSpace"]),
    page("splitter", "Splitter 分隔面板", "layout", 70, ["Splitter", "SplitterPanel"]),
    page("anchor", "Anchor 锚点", "navigation", 10, ["Anchor"]),
    page("breadcrumb", "Breadcrumb 面包屑", "navigation", 20, ["Breadcrumb"]),
    page("dropdown", "Dropdown 下拉菜单", "navigation", 30, ["Dropdown"]),
    page("menu", "Menu 导航菜单", "navigation", 40, ["Menu", "MenuItem", "MenuDivider", "MenuItemGroup", "SubMenu"]),
    page("pagination", "Pagination 分页", "navigation", 50, ["Pagination"]),
    page("steps", "Steps 步骤条", "navigation", 60, ["Steps"]),
    page("tabs", "Tabs 标签页", "navigation", 70, ["Tabs", "TabPane"]),
    page("auto-complete", "AutoComplete 自动完成", "data-entry", 10, ["AutoComplete"]),
    page("cascader", "Cascader 级联选择", "data-entry", 20, ["Cascader", "CascaderPanel"]),
    page("checkbox", "Checkbox 多选框", "data-entry", 30, ["Checkbox", "CheckboxGroup"]),
    page("color-picker", "ColorPicker 颜色选择器", "data-entry", 40, ["ColorPicker"]),
    page(
        "date-picker",
        "DatePicker 日期选择器",
        "data-entry",
        50,
        ["DatePicker", "DateRangePicker"],
        "calendar-outlined",
    ),
    page("form", "Form 表单", "data-entry", 60, ["Form", "FormItem", "FormList", "FormProvider", "FormErrorList"]),
    page(
        "input",
        "Input 输入框",
        "data-entry",
        70,
        ["Input", "PasswordInput", "SearchInput", "TextAreaInput", "OTPInput"],
    ),
    page("input-number", "InputNumber 数字输入框", "data-entry", 80, ["InputNumber"]),
    page("mentions", "Mentions 提及", "data-entry", 90, ["Mentions"]),
    page("radio", "Radio 单选框", "data-entry", 100, ["Radio", "RadioGroup", "RadioButton"]),
    page("rate", "Rate 评分", "data-entry", 110, ["Rate"]),
    page("select", "Select 选择器", "data-entry", 120, ["Select"]),
    page("slider", "Slider 滑动输入条", "data-entry", 130, ["Slider"]),
    page("switch", "Switch 开关", "data-entry", 140, ["Switch"]),
    page("time-picker", "TimePicker 时间选择器", "data-entry", 150, ["TimePicker", "TimeRangePicker"]),
    page("transfer", "Transfer 穿梭框", "data-entry", 160, ["Transfer"]),
    page("tree-select", "TreeSelect 树选择", "data-entry", 170, ["TreeSelect", "TreeSelectNode"]),
    page("upload", "Upload 上传", "data-entry", 180, ["Upload", "UploadDragger"]),
    page("avatar", "Avatar 头像", "data-display", 10, ["Avatar", "AvatarGroup"]),
    page("badge", "Badge 徽标数", "data-display", 20, ["Badge", "Ribbon"]),
    page("calendar", "Calendar 日历", "data-display", 30, ["Calendar", "LunarCalendar"]),
    page("card", "Card 卡片", "data-display", 40, ["Card", "CardGrid", "CardMeta"]),
    page("carousel", "Carousel 走马灯", "data-display", 50, ["Carousel"]),
    page("collapse", "Collapse 折叠面板", "data-display", 60, ["Collapse", "CollapsePanel"]),
    page("descriptions", "Descriptions 描述列表", "data-display", 70, ["Descriptions"]),
    page("empty", "Empty 空状态", "data-display", 80, ["Empty"]),
    page("image", "Image 图片", "data-display", 90, ["Image", "ImagePreviewGroup"]),
    page("listy", "Listy 虚拟列表", "data-display", 100, ["Listy"], "profile-outlined"),
    page("popover", "Popover 气泡卡片", "data-display", 110, ["Popover"]),
    page("qr-code", "QRCode 二维码", "data-display", 120, ["QRCode"]),
    page("segmented", "Segmented 分段控制器", "data-display", 130, ["Segmented"]),
    page("statistic", "Statistic 统计数值", "data-display", 140, ["Statistic", "StatisticTimer"]),
    page(
        "table",
        "Table 表格",
        "data-display",
        150,
        ["Table", "TableColumn", "TableColumnGroup", "TableSummary", "TableSummaryRow", "TableSummaryCell"],
    ),
    page("tag", "Tag 标签", "data-display", 160, ["Tag", "CheckableTag", "CheckableTagGroup"]),
    page("timeline", "Timeline 时间轴", "data-display", 170, ["Timeline", "TimelineItem"]),
    page("tooltip", "Tooltip 文字提示", "data-display", 180, ["Tooltip"]),
    page("tour", "Tour 漫游式引导", "data-display", 190, ["Tour"]),
    page("tree", "Tree 树形控件", "data-display", 200, ["Tree", "TreeNode", "DirectoryTree"]),
    page("alert", "Alert 警告提示", "feedback", 10, ["Alert", "AlertErrorBoundary"]),
    page("drawer", "Drawer 抽屉", "feedback", 20, ["Drawer"]),
    page("message", "Message 全局提示", "feedback", 30, ["Message"]),
    page("modal", "Modal 对话框", "feedback", 40, ["Modal", "ModalConfirm"]),
    page("notification", "Notification 通知提醒框", "feedback", 50, ["Notification"]),
    page("popconfirm", "Popconfirm 气泡确认框", "feedback", 60, ["Popconfirm"]),
    page("progress", "Progress 进度条", "feedback", 70, ["Progress"]),
    page("result", "Result 结果", "feedback", 80, ["Result"]),
    page(
        "skeleton",
        "Skeleton 骨架屏",
        "feedback",
        90,
        ["Skeleton", "SkeletonAvatar", "SkeletonButton", "SkeletonImage", "SkeletonInput", "SkeletonNode"],
    ),
    page("spin", "Spin 加载中", "feedback", 100, ["Spin"]),
    page("watermark", "Watermark 水印", "feedback", 110, ["Watermark"]),
    page("affix", "Affix 固钉", "other", 10, ["Affix"]),
    page("app", "App 包裹组件", "other", 20, ["App"]),
    page("border-beam", "BorderBeam 流光边框", "other", 30, ["BorderBeam"]),
    page("config-provider", "ConfigProvider 全局化配置", "other", 40, ["ConfigProvider", "ThemeToken"]),
    page("style-provider", "StyleProvider 样式配置", "other", 50, ["StyleProvider"]),
    page("happy-provider", "HappyProvider 交互特效", "other", 60, ["HappyProvider"]),
    page("echarts", "ECharts 图表", "extensions", 10, ["ECharts"], "fund-projection-screen-outlined", "charts"),
    page("g2", "G2 图表", "extensions", 20, ["G2"], "fund-projection-screen-outlined", "charts"),
    page(
        "infographic",
        "Infographic 信息图",
        "extensions",
        30,
        ["Infographic"],
        "deployment-unit-outlined",
        "charts",
    ),
    page("s2", "S2 多维表格", "extensions", 40, ["S2"], "table-outlined", "charts"),
    page("fragment", "Fragment 片段", "extensions", 50, ["Fragment"], subgroup="content"),
    page(
        "markdown",
        "Markdown 文档渲染",
        "extensions",
        60,
        ["Markdown"],
        "file-markdown-outlined",
        "content",
    ),
    page("prism", "Prism 代码高亮", "extensions", 70, ["Prism"], subgroup="content"),
    page("countdown", "CountDown 倒计时", "extensions", 90, ["CountDown"], "field-time-outlined", "tools"),
    page("count-up", "CountUp 数字动画", "extensions", 100, ["CountUp"], "rise-outlined", "tools"),
    page(
        "dnd-kit",
        "DndKit 拖拽排序",
        "extensions",
        110,
        ["DragDropProvider", "Draggable", "Droppable", "Sortable", "DragOverlay"],
        "drag-outlined",
        "tools",
    ),
    page("event-source", "EventSource 服务端事件", "extensions", 120, ["EventSource"], subgroup="tools"),
    page("img-crop", "ImgCrop 图片裁切", "extensions", 130, ["ImgCrop"], "scissor-outlined", "tools"),
    page("top-progress", "TopProgress 顶部进度条", "extensions", 140, ["TopProgress"], subgroup="tools"),
)

PAGES_BY_KEY = {item.key: item for item in PAGES}
COMPONENT_TO_PAGE = {component: item.key for item in PAGES for component in item.components}


# Most React exports keep the same name in Dash. Compound components, hooks,
# factories, and components sourced from companion React packages need an
# explicit display name in the overview's naming map.
REACT_COMPONENT_NAME_OVERRIDES = {
    "ECharts": "echarts",
    "S2": "@antv/s2",
    "FloatButtonGroup": "FloatButton.Group",
    "BackTop": "FloatButton.BackTop",
    "Icon": "@ant-design/icons Icon",
    "IconFont": "createFromIconfontCN",
    "Title": "Typography.Title",
    "Text": "Typography.Text",
    "Paragraph": "Typography.Paragraph",
    "Link": "Typography.Link",
    "GridBreakpoint": "Grid.useBreakpoint",
    "Header": "Layout.Header",
    "Sider": "Layout.Sider",
    "Content": "Layout.Content",
    "Footer": "Layout.Footer",
    "CompactSpace": "Space.Compact",
    "AddonSpace": "Space.Addon",
    "SplitterPanel": "Splitter.Panel",
    "MenuItem": "Menu.Item",
    "MenuDivider": "Menu.Divider",
    "MenuItemGroup": "Menu.ItemGroup",
    "SubMenu": "Menu.SubMenu",
    "TabPane": "Tabs.TabPane",
    "CascaderPanel": "Cascader.Panel",
    "CheckboxGroup": "Checkbox.Group",
    "DateRangePicker": "DatePicker.RangePicker",
    "FormItem": "Form.Item",
    "FormList": "Form.List",
    "FormProvider": "Form.Provider",
    "FormErrorList": "Form.ErrorList",
    "PasswordInput": "Input.Password",
    "SearchInput": "Input.Search",
    "TextAreaInput": "Input.TextArea",
    "OTPInput": "Input.OTP",
    "RadioGroup": "Radio.Group",
    "RadioButton": "Radio.Button",
    "TimeRangePicker": "TimePicker.RangePicker",
    "TreeSelectNode": "TreeSelect.TreeNode",
    "UploadDragger": "Upload.Dragger",
    "AvatarGroup": "Avatar.Group",
    "Ribbon": "Badge.Ribbon",
    "CardGrid": "Card.Grid",
    "CardMeta": "Card.Meta",
    "CollapsePanel": "Collapse.Panel",
    "ImagePreviewGroup": "Image.PreviewGroup",
    "StatisticTimer": "Statistic.Timer",
    "TableColumn": "Table.Column",
    "TableColumnGroup": "Table.ColumnGroup",
    "TableSummary": "Table.Summary",
    "TableSummaryRow": "Table.Summary.Row",
    "TableSummaryCell": "Table.Summary.Cell",
    "CheckableTag": "Tag.CheckableTag",
    "CheckableTagGroup": "Tag.CheckableTagGroup",
    "TimelineItem": "Timeline.Item",
    "TreeNode": "Tree.TreeNode",
    "DirectoryTree": "Tree.DirectoryTree",
    "AlertErrorBoundary": "Alert.ErrorBoundary",
    "Message": "message.useMessage",
    "ModalConfirm": "Modal.confirm",
    "Notification": "notification.useNotification",
    "SkeletonAvatar": "Skeleton.Avatar",
    "SkeletonButton": "Skeleton.Button",
    "SkeletonImage": "Skeleton.Image",
    "SkeletonInput": "Skeleton.Input",
    "SkeletonNode": "Skeleton.Node",
    "ThemeToken": "theme.useToken",
    "StyleProvider": "@ant-design/cssinjs.StyleProvider",
    "HappyProvider": "@ant-design/happy-work-theme.HappyProvider",
    "Markdown": "@ant-design/x-markdown.XMarkdown",
    "DragDropProvider": "@dnd-kit/react.DragDropProvider",
    "Draggable": "@dnd-kit/react.useDraggable",
    "Droppable": "@dnd-kit/react.useDroppable",
    "Sortable": "@dnd-kit/react/sortable.useSortable",
    "DragOverlay": "@dnd-kit/react.DragOverlay",
    "ImgCrop": "antd-img-crop.ImgCrop",
    "CountUp": "react-countup.CountUp",
    "CountDown": "react-countdown.Countdown",
    "TopProgress": "nprogress",
    "Prism": "PrismJS",
    "Fragment": "React.Fragment",
    "G2": "@antv/g2.Chart",
    "Infographic": "@antv/infographic.Infographic",
}

COMPONENT_NAME_MAPPINGS = tuple(
    (
        page_spec.category,
        REACT_COMPONENT_NAME_OVERRIDES.get(component, component),
        component,
    )
    for page_spec in PAGES
    for component in page_spec.components
)
