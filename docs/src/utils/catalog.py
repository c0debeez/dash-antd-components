"""Component documentation catalog.

Every generated Dash export must belong to exactly one primary documentation
page. Compound exports are intentionally grouped with the component users
reach for first, matching the Ant Design documentation structure.
"""

from __future__ import annotations

from dash_antd_components.Icon import IconName

from .frontmatter import document_sources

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


PAGES = tuple(
    sorted(
        (document.page for document in document_sources().values()),
        key=lambda page: (tuple(CATEGORY_TITLES).index(page.category), page.order, page.key),
    )
)
PAGES_BY_KEY = {item.key: item for item in PAGES}
COMPONENT_TO_PAGE = {component: item.key for item in PAGES for component in item.components}


# Most React exports keep the same name in Dash. Compound components, hooks,
# factories, and components sourced from companion React packages need an
# explicit display name in the overview's naming map.
REACT_COMPONENT_NAME_OVERRIDES = {
    "S2": "@antv/s2",
    "S2Export": "@antv/s2-react-components.Export",
    "S2Switcher": "@antv/s2-react-components.Switcher",
    "SocketIO": "socket.io-client Socket",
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
    "AvatarSkeleton": "Skeleton.Avatar",
    "ButtonSkeleton": "Skeleton.Button",
    "ImageSkeleton": "Skeleton.Image",
    "InputSkeleton": "Skeleton.Input",
    "NodeSkeleton": "Skeleton.Node",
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
    "Lottie": "lottie-react.Lottie",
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
