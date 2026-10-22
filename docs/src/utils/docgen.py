"""Generate compact API documentation from Dash component metadata."""

from __future__ import annotations

import argparse
import ast
import hashlib
import inspect
import json
import re
import shutil
import subprocess
from pathlib import Path
from typing import Any

import dash_antd_components as dac

from ..config import API_PATH, ASSETS_PATH, DOCS_ROOT, MARKDOWN_PATH, SEMANTIC_DOM_PATH
from ..metadata import PERSISTED_PROPS_BY_COMPONENT
from .catalog import CATEGORY_TITLES, COMPONENT_TO_PAGE, PAGES

METADATA_PATH = Path(inspect.getfile(dac)).resolve().parent / "metadata.json"
BUNDLE_PATH = ASSETS_PATH / "js" / "bundle.js"
SCHEMA_VERSION = 2

DEMO_FUNCTIONS_START = "/* BEGIN GENERATED DEMO FUNCTIONS */"
DEMO_FUNCTIONS_END = "/* END GENERATED DEMO FUNCTIONS */"
EARLY_LIBRARY_CAPTURE = re.compile(r"(?m)^(?:var|let|const)\s+\w+\s*=\s*window\.dash_antd_components\s*;")
DEMO_FUNCTION_CATEGORIES = frozenset(
    {
        "general",
        "layout",
        "navigation",
        "data-entry",
        "data-display",
        "feedback",
        "other",
        "extensions",
        "ecosystem",
    }
)

INTERNAL_PROPS = {"setProps", "loading_state"}
API_OMITTED_PROPS = {"dir", "hidden", "lang", "role", "tabIndex"}
DASH_PROPS = {
    "id",
    "key",
    "n_clicks",
    "n_blur",
    "n_submit",
    "activeTabKey",
    "affixed",
    "confirmed",
    "currentDataSource",
    "drawerSize",
    "dropInfo",
    "eventKey",
    "eventType",
    "expandedRowKeys",
    "filters",
    "halfCheckedKeys",
    "paginationInfo",
    "previous",
    "selectSource",
    "selectedNodes",
    "selectedRowKeys",
    "selectedRows",
    "sorter",
    "clickedChecked",
    "clickData",
    "doubleClickData",
    "hoverData",
    "selectedData",
    "relayoutData",
    "sortData",
    "filterData",
    "eventData",
    "formEvent",
    "selectionState",
    "viewState",
    "sortState",
    "filterState",
    "changedFile",
    "changeEvent",
    "changeExtra",
    "completeValue",
    "hoverValue",
    "inputValues",
    "resizeInfo",
    "downloadFile",
    "dropFiles",
    "loadedNode",
    "previewedFile",
    "removedFile",
    "scrollDirection",
    "scrollPosition",
    "searchDirection",
    "searchPrefix",
    "searchValue",
    "selectedOption",
    "selectedLabels",
    "selectedNode",
    "selectedPrefix",
    "selectedValue",
    "selectExtra",
    "sourceSelectedKeys",
    "stepInfo",
    "stepValue",
    "targetSelectedKeys",
    "persistence",
    "persisted_props",
    "persistence_type",
}
COMMON_PROPS = {
    "aria-*",
    "autoFocus",
    "className",
    "data-*",
    "prefixCls",
    "rootClassName",
    "style",
}

EFFECTIVE_DEFAULTS: dict[str, dict[str, str]] = {
    "Carousel": {
        "arrows": "False",
        "autoplay": "False",
        "autoplaySpeed": "3000",
        "adaptiveHeight": "False",
        "dotPlacement": "'bottom'",
        "dots": "True",
        "draggable": "False",
        "fade": "False",
        "infinite": "True",
        "speed": "500",
        "easing": "'linear'",
        "effect": "'scrollx'",
        "waitForAnimate": "False",
    },
    "DragDropProvider": {
        "eventTypes": "['dragEnd']",
        "dragMoveThrottle": "50",
        "publishState": "True",
    },
    "Draggable": {"tag": "'div'", "disabled": "False", "publishState": "True"},
    "Droppable": {"tag": "'div'", "disabled": "False", "publishState": "True"},
    "Sortable": {
        "tag": "'div'",
        "asChild": "False",
        "disabled": "False",
        "handleAriaLabel": "'Drag item'",
        "publishState": "True",
    },
    "DragOverlay": {"tag": "'div'", "disabled": "False"},
    "Chart": {
        "options": "{}",
        "responsive": "'auto'",
    },
    "Sheet": {
        "options": "{}",
        "sheetType": "'pivot'",
        "themeCfg": "{}",
    },
    "CountUp": {
        "start": "0",
        "duration": "2",
        "decimals": "0",
        "decimal": "'.'",
        "separator": "','",
        "useEasing": "True",
        "useGrouping": "True",
        "useIndianSeparators": "False",
        "redraw": "False",
        "startOnMount": "True",
        "enableScrollSpy": "True",
        "scrollSpyDelay": "0",
        "scrollSpyOnce": "True",
    },
    "CountDown": {
        "daysInHours": "False",
        "zeroPadTime": "2",
        "zeroPadDays": "2",
        "controlled": "False",
        "intervalDelay": "1000",
        "precision": "0",
        "autoStart": "True",
        "overtime": "False",
        "format": "'HH:mm:ss'",
        "emitTicks": "False",
    },
    "AutoComplete": {
        "allowClear": "False",
        "backfill": "False",
        "children": "dac.Input()",
        "defaultActiveFirstOption": "True",
        "disabled": "False",
        "getPopupContainer": "document.body",
        "popupMatchSelectWidth": "True",
        "showSearch": "True",
        "variant": "'outlined'",
        "virtual": "True",
    },
    "Cascader": {
        "allowClear": "True",
        "changeOnSelect": "False",
        "defaultValue": "[]",
        "disabled": "False",
        "displayRender": "labels => labels.join('/')",
        "expandTrigger": "'click'",
        "fieldNames": "{'label': 'label', 'value': 'value', 'children': 'children'}",
        "getPopupContainer": "document.body",
        "multiple": "False",
        "notFoundContent": "ConfigProvider.locale.Cascader.notFoundContent",
        "placement": "'bottomLeft'",
        "showCheckedStrategy": "'SHOW_PARENT'",
        "showSearch": "False",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "CascaderPanel": {
        "disabled": "False",
        "expandTrigger": "'click'",
        "multiple": "False",
    },
    "Checkbox": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
        "indeterminate": "False",
        "n_blur": "0",
    },
    "CheckboxGroup": {
        "defaultValue": "[]",
        "disabled": "False",
        "options": "[]",
        "value": "[]",
    },
    "ColorPicker": {
        "allowClear": "False",
        "arrow": "True",
        "defaultFormat": "'hex'",
        "disabled": "False",
        "disabledAlpha": "False",
        "disabledFormat": "False",
        "destroyOnHidden": "False",
        "mode": "'single'",
        "open": "False",
        "placement": "'bottomLeft'",
        "showText": "False",
        "size": "'medium'",
        "trigger": "'click'",
    },
    "DatePicker": {
        "allowClear": "True",
        "autoFocus": "False",
        "disabled": "False",
        "format": "'YYYY-MM-DD'",
        "inputReadOnly": "False",
        "locale": "'zh-cn'",
        "multiple": "False",
        "order": "True",
        "picker": "'date'",
        "placement": "'bottomLeft'",
        "preserveInvalidOnBlur": "False",
        "showTime": "False",
        "showNow": "True",
        "showWeek": "False",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "DateRangePicker": {
        "allowClear": "True",
        "allowEmpty": "[False, False]",
        "disabled": "False",
        "locale": "'zh-cn'",
        "order": "True",
        "picker": "'date'",
        "placement": "'bottomLeft'",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "Form": {
        "clearOnDestroy": "False",
        "colon": "True",
        "component": "'form'",
        "disabled": "False",
        "labelAlign": "'right'",
        "labelWrap": "False",
        "layout": "'horizontal'",
        "preserve": "True",
        "requiredMark": "True",
        "scrollToFirstError": "False",
        "size": "'medium'",
        "validateTrigger": "'onChange'",
        "variant": "'outlined'",
    },
    "FormItem": {
        "colon": "True",
        "hidden": "False",
        "labelAlign": "'right'",
        "layout": "'horizontal'",
        "noStyle": "False",
        "preserve": "True",
        "required": "False",
        "trigger": "'onChange'",
        "validateFirst": "False",
        "validateTrigger": "'onChange'",
    },
    "FormErrorList": {"visible": "True"},
    "FormProvider": {},
    "Input": {
        "allowClear": "False",
        "disabled": "False",
        "readOnly": "False",
        "showCount": "False",
        "size": "'medium'",
        "type": "'text'",
        "variant": "'outlined'",
        "n_blur": "0",
        "n_submit": "0",
    },
    "SearchInput": {
        "allowClear": "False",
        "enterButton": "False",
        "loading": "False",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "TextAreaInput": {
        "allowClear": "False",
        "autoSize": "False",
        "readOnly": "False",
        "showCount": "False",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "PasswordInput": {
        "action": "'click'",
        "iconRender": "visible ? EyeOutlined : EyeInvisibleOutlined",
        "variant": "'outlined'",
        "visibilityToggle": "True",
        "visible": "False",
    },
    "OTPInput": {
        "disabled": "False",
        "length": "6",
        "mask": "False",
        "size": "'medium'",
        "variant": "'outlined'",
    },
    "InputNumber": {
        "changeOnBlur": "True",
        "changeOnWheel": "False",
        "controls": "True",
        "disabled": "False",
        "keyboard": "True",
        "max": "9007199254740991",
        "min": "-9007199254740991",
        "mode": "'input'",
        "readOnly": "False",
        "size": "'medium'",
        "step": "1",
        "stringMode": "False",
        "variant": "'outlined'",
        "n_blur": "0",
        "n_submit": "0",
    },
    "Mentions": {
        "allowClear": "False",
        "autoFocus": "False",
        "autoSize": "False",
        "disabled": "False",
        "loading": "False",
        "notFoundContent": "ConfigProvider.locale.Mentions.notFoundContent",
        "options": "[]",
        "placement": "'bottom'",
        "prefix": "'@'",
        "readOnly": "False",
        "rows": "1",
        "size": "'medium'",
        "split": "' '",
        "variant": "'outlined'",
    },
    "Radio": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
    },
    "RadioGroup": {
        "block": "False",
        "buttonStyle": "'outline'",
        "disabled": "False",
        "optionType": "'default'",
        "orientation": "'horizontal'",
        "size": "'medium'",
        "vertical": "False",
    },
    "Rate": {
        "allowClear": "True",
        "allowHalf": "False",
        "autoFocus": "False",
        "character": "StarFilled",
        "count": "5",
        "defaultValue": "0",
        "disabled": "False",
        "hoverValue": "0",
        "keyboard": "True",
        "size": "'medium'",
        "n_blur": "0",
    },
    "Select": {
        "allowClear": "False",
        "defaultActiveFirstOption": "True",
        "defaultOpen": "False",
        "disabled": "False",
        "fieldNames": "{'label': 'label', 'value': 'value', 'options': 'options', 'groupLabel': 'label'}",
        "getPopupContainer": "document.body",
        "labelInValue": "False",
        "listHeight": "256",
        "loading": "False",
        "loadingIcon": "LoadingOutlined",
        "maxTagCount": "responsive",
        "menuItemSelectedIcon": "CheckOutlined",
        "notFoundContent": "ConfigProvider.locale.Select.notFoundContent",
        "optionLabelProp": "'children'",
        "placement": "'bottomLeft'",
        "popupMatchSelectWidth": "True",
        "removeIcon": "CloseOutlined",
        "showSearch": "mode in ('multiple', 'tags') ? True : False",
        "size": "'medium'",
        "suffixIcon": "DownOutlined",
        "variant": "'outlined'",
        "virtual": "True",
    },
    "Table": {
        "bordered": "False",
        "getPopupContainer": "HTMLTableElement",
        "loading": "False",
        "locale": "ConfigProvider.locale.Table",
        "rowKey": "'key'",
        "rowHoverable": "True",
        "showHeader": "True",
        "showSorterTooltip": "{'target': 'full-header'}",
        "size": "'large'",
        "sortDirections": "['ascend', 'descend']",
        "tableLayout": "hasFixedHeaderOrColumnOrEllipsis ? 'fixed' : 'auto'",
    },
    "Slider": {
        "defaultValue": "range ? [0, 0] : 0",
        "marks": "{}",
        "disabled": "False",
        "dots": "False",
        "included": "True",
        "keyboard": "True",
        "max": "100",
        "min": "0",
        "orientation": "'horizontal'",
        "range": "False",
        "reverse": "False",
        "step": "1",
        "vertical": "False",
    },
    "Switch": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
        "loading": "False",
        "size": "'medium'",
        "n_blur": "0",
        "n_clicks": "0",
    },
    "TimePicker": {
        "allowClear": "True",
        "changeOnScroll": "False",
        "disabled": "False",
        "format": "'HH:mm:ss'",
        "hideDisabledOptions": "False",
        "hourStep": "1",
        "inputReadOnly": "False",
        "needConfirm": "False",
        "minuteStep": "1",
        "open": "False",
        "placement": "'bottomLeft'",
        "placeholder": "ConfigProvider.locale.TimePicker.placeholder",
        "previewValue": "'hover'",
        "secondStep": "1",
        "showNow": "True",
        "size": "'medium'",
        "use12Hours": "False",
        "variant": "'outlined'",
    },
    "TimeRangePicker": {
        "allowClear": "True",
        "allowEmpty": "[False, False]",
        "disabled": "False",
        "order": "True",
        "placement": "'bottomLeft'",
        "size": "'medium'",
        "use12Hours": "False",
        "variant": "'outlined'",
    },
    "Transfer": {
        "actions": "['>', '<']",
        "dataSource": "[]",
        "disabled": "False",
        "locale": "ConfigProvider.locale.Transfer",
        "oneWay": "False",
        "pagination": "False",
        "selectedKeys": "[]",
        "showSearch": "False",
        "showSelectAll": "True",
        "targetKeys": "[]",
    },
    "TreeSelect": {
        "allowClear": "False",
        "disabled": "False",
        "fieldNames": "{'label': 'label', 'value': 'value', 'children': 'children'}",
        "getPopupContainer": "document.body",
        "labelInValue": "False",
        "listHeight": "256",
        "multiple": "False",
        "notFoundContent": "ConfigProvider.locale.TreeSelect.notFoundContent",
        "placement": "'bottomLeft'",
        "popupMatchSelectWidth": "True",
        "showCheckedStrategy": "'SHOW_CHILD'",
        "showSearch": "single: False; multiple: True",
        "suffixIcon": "DownOutlined",
        "treeCheckable": "False",
        "treeCheckStrictly": "False",
        "treeData": "[]",
        "treeDataSimpleMode": "False",
        "treeDefaultExpandAll": "False",
        "treeExpandAction": "False",
        "treeIcon": "False",
        "treeLine": "False",
        "treeLoadedKeys": "[]",
        "treeNodeLabelProp": "'title'",
        "variant": "'outlined'",
        "virtual": "True",
    },
    "TreeSelectNode": {
        "disableCheckbox": "False",
        "disabled": "False",
        "isLeaf": "False",
        "selectable": "True",
    },
    "Upload": {
        "directory": "False",
        "disabled": "False",
        "isImageUrl": "antd/upload/utils.isImageUrl",
        "listType": "'text'",
        "method": "'post'",
        "multiple": "False",
        "name": "'file'",
        "openFileDialogOnClick": "True",
        "pastable": "False",
        "progress": "{'strokeWidth': 2, 'showInfo': False}",
        "showUploadList": "True",
        "withCredentials": "False",
    },
    "UploadDragger": {
        "directory": "False",
        "disabled": "False",
        "isImageUrl": "antd/upload/utils.isImageUrl",
        "listType": "'text'",
        "method": "'post'",
        "multiple": "False",
        "name": "'file'",
        "openFileDialogOnClick": "True",
        "pastable": "False",
        "progress": "{'strokeWidth': 2, 'showInfo': False}",
        "showUploadList": "True",
        "withCredentials": "False",
    },
    "Anchor": {
        "affix": "True",
        "bounds": "5",
        "direction": "'vertical'",
        "offsetTop": "0",
        "replace": "False",
        "showInkInFixed": "False",
        "targetContainer": "window",
        "n_clicks": "0",
    },
    "Breadcrumb": {
        "dropdownIcon": "DownOutlined",
        "separator": "'/'",
        "n_clicks": "0",
    },
    "Dropdown": {
        "arrow": "False",
        "autoAdjustOverflow": "True",
        "autoFocus": "False",
        "destroyOnHidden": "False",
        "placement": "'bottomLeft'",
        "trigger": "['hover']",
        "mouseEnterDelay": "0.15",
        "mouseLeaveDelay": "0.1",
        "n_clicks": "0",
    },
    "Menu": {
        "forceSubMenuRender": "False",
        "inlineIndent": "24",
        "mode": "'vertical'",
        "multiple": "False",
        "overflowedIndicator": "EllipsisOutlined",
        "selectable": "True",
        "subMenuCloseDelay": "0.1",
        "subMenuOpenDelay": "0",
        "theme": "'light'",
        "triggerSubMenuAction": "'hover'",
        "popupContainer": "document.body",
        "n_clicks": "0",
    },
    "MenuItem": {"danger": "False", "disabled": "False"},
    "MenuDivider": {"dashed": "False"},
    "Pagination": {
        "defaultCurrent": "1",
        "defaultPageSize": "10",
        "hideOnSinglePage": "False",
        "pageSizeOptions": "[10, 20, 50, 100]",
        "showLessItems": "False",
        "showQuickJumper": "False",
        "showTitle": "True",
        "size": "'medium'",
        "total": "0",
        "totalBoundaryShowSizeChanger": "50",
    },
    "Steps": {
        "clickable": "False",
        "items": "[]",
        "current": "0",
        "initial": "0",
        "status": "'process'",
        "type": "'default'",
        "variant": "'filled'",
        "size": "'medium'",
        "orientation": "'horizontal'",
        "direction": "'horizontal'",
        "titlePlacement": "'horizontal'",
        "labelPlacement": "'horizontal'",
        "progressDot": "False",
        "responsive": "True",
    },
    "Tabs": {
        "addIcon": "PlusOutlined",
        "defaultActiveKey": "items[0].key",
        "more": "{'icon': 'EllipsisOutlined', 'trigger': 'hover'}",
        "removeIcon": "CloseOutlined",
        "items": "[]",
        "type": "'line'",
        "size": "'medium'",
        "centered": "False",
        "tabPlacement": "'top'",
        "tabPosition": "'top'",
        "animated": "{'inkBar': True, 'tabPane': False}",
        "destroyOnHidden": "False",
        "destroyInactiveTabPane": "False",
        "hideAdd": "False",
        "n_clicks": "0",
    },
    "TabPane": {
        "forceRender": "False",
        "destroyOnHidden": "False",
        "closable": "True",
    },
    "Skeleton": {
        "active": "False",
        "avatar": "False",
        "paragraph": "True",
        "round": "False",
        "title": "True",
    },
    "AvatarSkeleton": {
        "active": "False",
        "shape": "'circle'",
        "size": "'medium'",
    },
    "ButtonSkeleton": {
        "active": "False",
        "block": "False",
        "shape": "'default'",
        "size": "'medium'",
    },
    "InputSkeleton": {
        "active": "False",
        "block": "False",
        "size": "'medium'",
    },
    "ImageSkeleton": {"active": "False"},
    "NodeSkeleton": {"active": "False"},
    "Button": {
        "autoInsertSpace": "True",
        "block": "False",
        "color": "'primary' if variant == 'solid' else 'default'",
        "danger": "False",
        "disabled": "False",
        "ghost": "False",
        "htmlType": "'button'",
        "iconPlacement": "'start'",
        "loading": "False",
        "loadingIcon": "LoadingOutlined",
        "shape": "'default'",
        "size": "'medium'",
        "type": "'default'",
        "n_clicks": "0",
        "debounce": "False",
    },
    "FloatButton": {
        "type": "'default'",
        "shape": "'circle'",
        "htmlType": "'button'",
        "disabled": "False",
        "n_clicks": "0",
    },
    "FloatButtonGroup": {
        "closeIcon": "CloseOutlined",
        "placement": "'top'",
        "shape": "'circle'",
        "n_clicks": "0",
    },
    "BackTop": {
        "visibilityHeight": "400",
        "duration": "450",
        "showProgress": "False",
        "target": "window",
        "type": "'default'",
        "shape": "'circle'",
        "htmlType": "'button'",
        "disabled": "False",
        "n_clicks": "0",
    },
    "Icon": {"spin": "False", "n_clicks": "0", "debounce": "False"},
    "IconFont": {
        "spin": "False",
        "extraCommonProps": "{}",
        "n_clicks": "0",
        "debounce": "False",
    },
    "Typography": {"component": "'span'"},
    "Title": {
        "level": "1",
        "disabled": "False",
        "editable": "False",
        "copyable": "False",
        "ellipsis": "False",
        "code": "False",
        "mark": "False",
        "underline": "False",
        "delete": "False",
        "italic": "False",
        "n_clicks": "0",
    },
    "Text": {
        "disabled": "False",
        "editable": "False",
        "copyable": "False",
        "ellipsis": "False",
        "code": "False",
        "mark": "False",
        "underline": "False",
        "delete": "False",
        "strong": "False",
        "keyboard": "False",
        "italic": "False",
        "n_clicks": "0",
    },
    "Paragraph": {
        "disabled": "False",
        "editable": "False",
        "copyable": "False",
        "ellipsis": "False",
        "code": "False",
        "mark": "False",
        "underline": "False",
        "delete": "False",
        "strong": "False",
        "keyboard": "False",
        "italic": "False",
        "n_clicks": "0",
    },
    "Link": {
        "disabled": "False",
        "editable": "False",
        "copyable": "False",
        "ellipsis": "False",
        "code": "False",
        "mark": "False",
        "underline": "False",
        "delete": "False",
        "strong": "False",
        "keyboard": "False",
        "italic": "False",
        "refresh": "False",
        "n_clicks": "0",
    },
    "Divider": {
        "type": "'horizontal'",
        "orientation": "'horizontal'",
        "vertical": "False",
        "titlePlacement": "'center'",
        "dashed": "False",
        "variant": "'solid'",
        "plain": "False",
    },
    "Flex": {
        "vertical": "False",
        "orientation": "'horizontal'",
        "wrap": "'nowrap'",
        "justify": "'normal'",
        "align": "'normal'",
        "flex": "'normal'",
        "component": "'div'",
    },
    "Row": {
        "gutter": "0",
        "align": "'top'",
        "justify": "'start'",
        "wrap": "True",
    },
    "Col": {"offset": "0", "order": "0", "pull": "0", "push": "0"},
    "Sider": {
        "collapsedWidth": "80",
        "collapsible": "False",
        "defaultCollapsed": "False",
        "reverseArrow": "False",
        "theme": "'dark'",
        "width": "200",
    },
    "Masonry": {
        "columns": "3",
        "gutter": "0",
        "fresh": "False",
        "layout": "[]",
    },
    "Space": {
        "size": "'small'",
        "vertical": "False",
        "direction": "'horizontal'",
        "orientation": "'horizontal'",
        "wrap": "False",
    },
    "CompactSpace": {
        "block": "False",
        "direction": "'horizontal'",
        "orientation": "'horizontal'",
        "vertical": "False",
        "size": "'medium'",
    },
    "Splitter": {
        "layout": "'horizontal'",
        "orientation": "'horizontal'",
        "vertical": "False",
        "destroyOnHidden": "False",
        "lazy": "False",
        "sizes": "[]",
        "collapsed": "[]",
    },
    "SplitterPanel": {
        "collapsible": "False",
        "resizable": "True",
    },
    "ConfigProvider": {
        "prefixCls": "'ant'",
        "iconPrefixCls": "'anticon'",
        "locale": "'zh-cn'",
        "direction": "'ltr'",
        "virtual": "True",
        "popupOverflow": "'viewport'",
        "getPopupContainer": "document.body",
        "getTargetContainer": "window",
    },
    "Affix": {"offsetTop": "0", "target": "window"},
    "Alert": {
        "banner": "False",
        "variant": "'outlined'",
        "closable": "False",
        "showIcon": "banner ? True : False",
        "type": "banner ? 'warning' : 'info'",
    },
    "App": {"component": "'div'"},
    "Avatar": {"gap": "4", "shape": "'circle'", "size": "'medium'", "draggable": "True"},
    "AvatarGroup": {"size": "'medium'", "shape": "'circle'"},
    "Badge": {"dot": "False", "overflowCount": "99", "showZero": "False"},
    "BorderBeam": {"count": "1", "duration": "6", "lineWidth": "'1px'", "size": "100"},
    "Calendar": {
        "fullscreen": "True",
        "showWeek": "False",
        "mode": "'month'",
        "locale": "ConfigProvider.locale.Calendar",
    },
    "Card": {
        "variant": "'outlined'",
        "hoverable": "False",
        "loading": "False",
        "size": "'medium'",
        "defaultActiveTabKey": "tabList[0].key",
    },
    "CardGrid": {"hoverable": "True"},
    "CheckableTag": {"checked": "False"},
    "Collapse": {
        "accordion": "False",
        "bordered": "True",
        "destroyOnHidden": "False",
        "activeKey": "items[0].key if accordion else None",
        "expandIconPlacement": "'start'",
        "ghost": "False",
        "size": "'medium'",
    },
    "Descriptions": {
        "bordered": "False",
        "colon": "True",
        "column": "3",
        "layout": "'horizontal'",
        "size": "'large'",
    },
    "DirectoryTree": {"expandAction": "'click'"},
    "Drawer": {
        "closable": "True",
        "destroyOnHidden": "False",
        "forceRender": "False",
        "getContainer": "document.body",
        "keyboard": "True",
        "loading": "False",
        "mask": "True",
        "open": "False",
        "placement": "'right'",
        "push": "{'distance': 180}",
        "size": "'default'",
        "zIndex": "1000",
    },
    "Empty": {"image": "Empty.PRESENTED_IMAGE_DEFAULT"},
    "Image": {"preview": "True"},
    "Listy": {"items": "[]", "sticky": "False", "virtual": "False"},
    "Message": {"duration": "3", "pauseOnHover": "True"},
    "Modal": {
        "centered": "False",
        "closable": "True",
        "confirmLoading": "False",
        "cancelText": "ConfigProvider.locale.Modal.cancelText",
        "closeIcon": "CloseOutlined",
        "destroyOnHidden": "False",
        "forceRender": "False",
        "footer": "[Cancel, OK]",
        "getContainer": "document.body",
        "keyboard": "True",
        "mask": "True",
        "okType": "'primary'",
        "scrollLock": "True",
        "open": "False",
        "okText": "ConfigProvider.locale.Modal.okText",
        "width": "520",
        "zIndex": "1000",
    },
    "ModalConfirm": {
        "centered": "False",
        "closable": "False",
        "keyboard": "True",
        "cancelText": "ConfigProvider.locale.Modal.cancelText",
        "closeIcon": "None",
        "icon": "ExclamationCircleFilled",
        "mask": "True",
        "okType": "'primary'",
        "width": "416",
        "zIndex": "1000",
        "okText": "ConfigProvider.locale.Modal.okText",
    },
    "Notification": {
        "closable": "True",
        "closeIcon": "True",
        "duration": "4.5",
        "pauseOnHover": "True",
        "placement": "'topRight'",
        "bottom": "24",
        "rtl": "False",
        "top": "24",
        "getContainer": "document.body",
        "stack": "{'threshold': 3}",
    },
    "Popconfirm": {
        "cancelText": "ConfigProvider.locale.Popconfirm.cancelText",
        "disabled": "False",
        "icon": "ExclamationCircleFilled",
        "okText": "ConfigProvider.locale.Popconfirm.okText",
        "okType": "'primary'",
        "showCancel": "True",
    },
    "Progress": {
        "format": "percent => `${percent}%`",
        "percent": "0",
        "showInfo": "True",
        "strokeLinecap": "'round'",
        "type": "'line'",
        "size": "'medium'",
    },
    "QRCode": {
        "type": "'canvas'",
        "size": "160",
        "iconSize": "40",
        "color": "'#000'",
        "bgColor": "'transparent'",
        "marginSize": "0",
        "bordered": "True",
        "errorLevel": "'M'",
        "boostLevel": "True",
        "status": "'active'",
    },
    "Result": {"status": "'info'"},
    "Ribbon": {"placement": "'end'"},
    "Segmented": {
        "block": "False",
        "disabled": "False",
        "options": "[]",
        "defaultValue": "options[0].value",
        "orientation": "'horizontal'",
        "size": "'medium'",
        "vertical": "False",
        "shape": "'default'",
    },
    "Spin": {"fullscreen": "False", "size": "'medium'", "spinning": "True"},
    "Statistic": {"decimalSeparator": "'.'", "groupSeparator": "','", "loading": "False"},
    "StatisticTimer": {"format": "'HH:mm:ss'"},
    "Tag": {
        "closeIcon": "False",
        "disabled": "False",
        "variant": "'filled'",
        "color": "variant == 'solid' ? 'default' : None",
    },
    "Timeline": {
        "mode": "'start'",
        "orientation": "'vertical'",
        "reverse": "False",
        "titleSpan": "12",
        "variant": "'outlined'",
    },
    "Tour": {
        "arrow": "True",
        "closeIcon": "True",
        "disabledInteraction": "False",
        "keyboard": "True",
        "placement": "'bottom'",
        "mask": "True",
        "gap": "{'offset': 6, 'radius': 2}",
        "type": "'default'",
        "scrollIntoViewOptions": "True",
        "zIndex": "1001",
        "getPopupContainer": "document.body",
    },
    "Tree": {
        "autoExpandParent": "False",
        "blockNode": "False",
        "checkable": "False",
        "checkStrictly": "False",
        "checkedKeys": "[]",
        "defaultCheckedKeys": "[]",
        "defaultExpandedKeys": "[]",
        "defaultSelectedKeys": "[]",
        "expandedKeys": "[]",
        "defaultExpandAll": "False",
        "defaultExpandParent": "True",
        "disabled": "False",
        "draggable": "False",
        "multiple": "False",
        "fieldNames": "{'title': 'title', 'key': 'key', 'children': 'children'}",
        "loadedKeys": "[]",
        "selectable": "True",
        "showIcon": "False",
        "showLine": "False",
        "virtual": "True",
    },
    "Watermark": {
        "width": "120",
        "height": "64",
        "inherit": "True",
        "rotate": "-22",
        "zIndex": "999",
        "gap": "[100, 100]",
        "offset": "[gap[0] / 2, gap[1] / 2]",
        "font": "{}",
    },
}

ANTD_VERSIONS = {
    ("AutoComplete", "allowClear"): "object: 5.8.0",
    ("AutoComplete", "classNames"): "6.0.0",
    ("AutoComplete", "status"): "4.19.0",
    ("AutoComplete", "styles"): "6.0.0",
    ("AutoComplete", "variant"): "5.13.0",
    ("AutoComplete", "virtual"): "4.1.0",
    ("Cascader", "allowClear"): "object: 5.8.0",
    ("Cascader", "classNames"): "5.25.0",
    ("Cascader", "expandIcon"): "4.4.0",
    ("Cascader", "loadingIcon"): "6.3.0",
    ("Cascader", "maxTagCount"): "4.17.0",
    ("Cascader", "maxTagPlaceholder"): "4.17.0",
    ("Cascader", "maxTagTextLength"): "4.17.0",
    ("Cascader", "multiple"): "4.17.0",
    ("Cascader", "optionRender"): "5.16.0",
    ("Cascader", "open"): "4.17.0",
    ("Cascader", "placement"): "4.17.0",
    ("Cascader", "prefix"): "5.22.0",
    ("Cascader", "showCheckedStrategy"): "4.20.0",
    ("Cascader", "status"): "4.19.0",
    ("Cascader", "styles"): "5.25.0",
    ("Cascader", "variant"): "5.13.0; underlined: 5.24.0",
    ("Checkbox", "classNames"): "6.0.0",
    ("Checkbox", "styles"): "6.0.0",
    ("CheckboxGroup", "options"): "className: 5.25.0",
    ("ColorPicker", "arrow"): "6.3.0",
    ("ColorPicker", "classNames"): "6.0.0",
    ("ColorPicker", "defaultFormat"): "5.9.0",
    ("ColorPicker", "disabledAlpha"): "5.8.0",
    ("ColorPicker", "disabledFormat"): "5.22.0",
    ("ColorPicker", "destroyOnHidden"): "5.25.0",
    ("ColorPicker", "mode"): "5.20.0",
    ("ColorPicker", "onChangeComplete"): "5.7.0",
    ("ColorPicker", "onClear"): "5.6.0",
    ("ColorPicker", "panelRender"): "5.7.0",
    ("ColorPicker", "showText"): "5.7.0",
    ("ColorPicker", "size"): "5.7.0",
    ("ColorPicker", "styles"): "6.0.0",
    ("Anchor", "affix"): "object: 5.19.0",
    ("Anchor", "classNames"): "6.0.0",
    ("Anchor", "direction"): "5.2.0",
    ("Anchor", "items"): "5.1.0; targetOffset: 6.4.0",
    ("Anchor", "replace"): "5.7.0",
    ("Anchor", "styles"): "6.0.0",
    ("Breadcrumb", "classNames"): "6.0.0",
    ("Breadcrumb", "dropdownIcon"): "6.2.0",
    ("Breadcrumb", "items"): "5.3.0",
    ("Breadcrumb", "styles"): "6.0.0",
    ("Dropdown", "autoAdjustOverflow"): "5.2.0",
    ("Dropdown", "classNames"): "6.0.0",
    ("Dropdown", "destroyOnHidden"): "5.25.0",
    ("Dropdown", "placement"): "left/right placements: 6.5.0",
    ("Dropdown", "popupRender"): "5.25.0",
    ("Dropdown", "styles"): "6.0.0",
    ("Menu", "classNames"): "6.0.0",
    ("Menu", "expandIcon"): "4.9.0",
    ("Menu", "items"): "4.20.0",
    ("Menu", "styles"): "6.0.0",
    ("Menu", "tooltip"): "6.3.0",
    ("MenuItem", "extra"): "5.21.0",
    ("Pagination", "align"): "5.19.0",
    ("Pagination", "showSizeChanger"): "SelectProps: 5.21.0",
    ("Steps", "classNames"): "6.0.0",
    ("Steps", "items"): "4.24.0",
    ("Steps", "percent"): "4.5.0",
    ("Steps", "styles"): "6.0.0",
    ("Tabs", "centered"): "4.4.0",
    ("Tabs", "classNames"): "6.0.0",
    ("Tabs", "destroyOnHidden"): "5.25.0",
    ("Tabs", "indicator"): "5.13.0",
    ("Tabs", "items"): "4.23.0",
    ("Tabs", "more"): "5.17.0",
    ("Tabs", "styles"): "6.0.0",
    ("Button", "autoInsertSpace"): "5.17.0",
    ("Button", "classNames"): "6.0.0",
    ("Button", "color"): "5.21.0; PresetColors 5.23.0; solid default 6.4.0",
    ("Button", "loading"): "icon 5.23.0",
    ("Button", "loadingIcon"): "6.3.0",
    ("Button", "shape"): "5.27.0",
    ("Button", "styles"): "6.0.0",
    ("Button", "variant"): "5.21.0",
    ("Typography", "classNames"): "6.0.0",
    ("Typography", "styles"): "6.0.0",
    ("Title", "classNames"): "6.0.0",
    ("Title", "styles"): "6.0.0",
    ("Title", "actions"): "6.4.0",
    ("Text", "classNames"): "6.0.0",
    ("Text", "styles"): "6.0.0",
    ("Text", "actions"): "6.4.0",
    ("Paragraph", "classNames"): "6.0.0",
    ("Paragraph", "styles"): "6.0.0",
    ("Paragraph", "actions"): "6.4.0",
    ("Link", "classNames"): "6.0.0",
    ("Link", "styles"): "6.0.0",
    ("Link", "actions"): "6.4.0",
    ("Divider", "classNames"): "6.0.0",
    ("Divider", "plain"): "4.2.0",
    ("Divider", "size"): "5.25.0",
    ("Divider", "styles"): "6.0.0",
    ("Divider", "variant"): "5.20.0",
    ("Flex", "vertical"): "5.10.0",
    ("Flex", "wrap"): "boolean: 5.17.0",
    ("Row", "align"): "responsive object: 4.24.0",
    ("Row", "gutter"): "string: 5.28.0",
    ("Row", "justify"): "responsive object: 4.24.0",
    ("Row", "wrap"): "4.8.0",
    ("Col", "xxxl"): "6.3.0",
    ("Sider", "breakpoint"): "xxxl: 6.3.0",
    ("Masonry", "classNames"): "6.0.0",
    ("Masonry", "fresh"): "6.0.0",
    ("Masonry", "styles"): "6.0.0",
    ("Space", "align"): "4.2.0",
    ("Space", "separator"): "4.7.0",
    ("Space", "size"): "array: 4.9.0",
    ("Space", "wrap"): "4.9.0",
    ("CompactSpace", "block"): "4.24.0",
    ("CompactSpace", "size"): "4.24.0",
    ("AddonSpace", "children"): "5.29.0",
    ("Splitter", "classNames"): "6.0.0",
    ("Splitter", "collapsible"): "6.4.0",
    ("Splitter", "destroyOnHidden"): "6.4.0",
    ("Splitter", "draggerIcon"): "6.0.0",
    ("Splitter", "draggerDoubleClickIndex"): "6.3.0",
    ("Splitter", "lazy"): "5.23.0",
    ("Splitter", "styles"): "6.0.0",
    ("SplitterPanel", "collapsible"): "showCollapsibleIcon: 5.27.0",
    ("SplitterPanel", "destroyOnHidden"): "6.4.0",
    ("ConfigProvider", "componentDisabled"): "4.21.0",
    ("ConfigProvider", "getTargetContainer"): "4.2.0",
    ("ConfigProvider", "iconPrefixCls"): "4.11.0",
    ("ConfigProvider", "popupMatchSelectWidth"): "5.5.0",
    ("ConfigProvider", "popupOverflow"): "5.5.0",
    ("ConfigProvider", "theme"): "5.0.0",
    ("ConfigProvider", "variant"): "5.19.0",
    ("ConfigProvider", "virtual"): "4.3.0",
    ("ConfigProvider", "warning"): "5.10.0",
}

for _semantic_component in json.loads(SEMANTIC_DOM_PATH.read_text(encoding="utf-8")):
    ANTD_VERSIONS.setdefault((_semantic_component, "classNames"), "6.0.0")
    ANTD_VERSIONS.setdefault((_semantic_component, "styles"), "6.0.0")

GLOBAL_CONFIG = {
    ("AutoComplete", "classNames"): "ConfigProvider.autoComplete.classNames",
    ("AutoComplete", "disabled"): "ConfigProvider.componentDisabled",
    ("AutoComplete", "size"): "ConfigProvider.componentSize",
    ("AutoComplete", "styles"): "ConfigProvider.autoComplete.styles",
    ("AutoComplete", "virtual"): "ConfigProvider.virtual",
    ("Cascader", "allowClear"): "ConfigProvider.cascader.clearIcon",
    ("Cascader", "classNames"): "ConfigProvider.cascader.classNames",
    ("Cascader", "disabled"): "ConfigProvider.componentDisabled",
    ("Cascader", "expandIcon"): "ConfigProvider.cascader.expandIcon",
    ("Cascader", "loadingIcon"): "ConfigProvider.cascader.loadingIcon",
    ("Cascader", "removeIcon"): "ConfigProvider.cascader.removeIcon",
    ("Cascader", "size"): "ConfigProvider.componentSize",
    ("Cascader", "showSearch"): "ConfigProvider.cascader.searchIcon",
    ("Cascader", "styles"): "ConfigProvider.cascader.styles",
    ("Cascader", "suffixIcon"): "ConfigProvider.cascader.suffixIcon",
    ("Cascader", "variant"): "ConfigProvider.variant",
    ("Checkbox", "classNames"): "ConfigProvider.checkbox.classNames",
    ("Checkbox", "disabled"): "ConfigProvider.componentDisabled",
    ("Checkbox", "styles"): "ConfigProvider.checkbox.styles",
    ("CheckboxGroup", "disabled"): "ConfigProvider.componentDisabled",
    ("ColorPicker", "arrow"): "ConfigProvider.colorPicker.arrow",
    ("ColorPicker", "classNames"): "ConfigProvider.colorPicker.classNames",
    ("ColorPicker", "disabled"): "ConfigProvider.componentDisabled",
    ("ColorPicker", "size"): "ConfigProvider.componentSize",
    ("ColorPicker", "styles"): "ConfigProvider.colorPicker.styles",
    ("Anchor", "classNames"): "ConfigProvider.anchor.classNames",
    ("Anchor", "styles"): "ConfigProvider.anchor.styles",
    ("Breadcrumb", "classNames"): "ConfigProvider.breadcrumb.classNames",
    ("Breadcrumb", "styles"): "ConfigProvider.breadcrumb.styles",
    ("Dropdown", "classNames"): "ConfigProvider.dropdown.classNames",
    ("Dropdown", "styles"): "ConfigProvider.dropdown.styles",
    ("Menu", "classNames"): "ConfigProvider.menu.classNames",
    ("Menu", "expandIcon"): "ConfigProvider.menu.expandIcon",
    ("Menu", "styles"): "ConfigProvider.menu.styles",
    ("Steps", "classNames"): "ConfigProvider.steps.classNames",
    ("Steps", "styles"): "ConfigProvider.steps.styles",
    ("Tabs", "addIcon"): "ConfigProvider.tabs.addIcon",
    ("Tabs", "classNames"): "ConfigProvider.tabs.classNames",
    ("Tabs", "removeIcon"): "ConfigProvider.tabs.removeIcon",
    ("Tabs", "styles"): "ConfigProvider.tabs.styles",
    ("Button", "disabled"): "ConfigProvider.componentDisabled",
    ("Button", "size"): "ConfigProvider.componentSize",
    ("Divider", "classNames"): "ConfigProvider.divider.classNames",
    ("Divider", "styles"): "ConfigProvider.divider.styles",
    ("Flex", "vertical"): "ConfigProvider.flex.vertical",
    ("Masonry", "classNames"): "ConfigProvider.masonry.classNames",
    ("Masonry", "styles"): "ConfigProvider.masonry.styles",
    ("Space", "classNames"): "ConfigProvider.space.classNames",
    ("Space", "size"): "ConfigProvider.space.size",
    ("Space", "styles"): "ConfigProvider.space.styles",
    ("Splitter", "classNames"): "ConfigProvider.splitter.classNames",
    ("Splitter", "styles"): "ConfigProvider.splitter.styles",
    ("Select", "allowClear"): "ConfigProvider.select.allowClear",
    ("Select", "classNames"): "ConfigProvider.select.classNames",
    ("Select", "loadingIcon"): "ConfigProvider.select.loadingIcon",
    ("Select", "menuItemSelectedIcon"): "ConfigProvider.select.menuItemSelectedIcon",
    ("Select", "removeIcon"): "ConfigProvider.select.removeIcon",
    ("Select", "showSearch"): "ConfigProvider.select.showSearch",
    ("Select", "styles"): "ConfigProvider.select.styles",
    ("Select", "suffixIcon"): "ConfigProvider.select.suffixIcon",
    ("Select", "variant"): "ConfigProvider.select.variant",
    ("Table", "classNames"): "ConfigProvider.table.classNames",
    ("Table", "expandable"): "ConfigProvider.table.expandable.expandIcon",
    ("Table", "rowKey"): "ConfigProvider.table.rowKey",
    ("Table", "scroll"): "ConfigProvider.table.scroll",
    ("Table", "styles"): "ConfigProvider.table.styles",
}

for _component, _config_name in {
    "Title": "typography",
    "Text": "typography",
    "Paragraph": "typography",
    "Pagination": "pagination",
    "Form": "form",
    "Input": "input",
    "PasswordInput": "inputPassword",
    "SearchInput": "inputSearch",
    "TextAreaInput": "textArea",
    "OTPInput": "otp",
    "InputNumber": "inputNumber",
    "Mentions": "mentions",
    "Slider": "slider",
    "Switch": "switch",
    "TimePicker": "timePicker",
    "Transfer": "transfer",
    "Upload": "upload",
    "Badge": "badge",
    "Ribbon": "ribbon",
    "Calendar": "calendar",
    "Card": "card",
    "Collapse": "collapse",
    "Descriptions": "descriptions",
    "Empty": "empty",
    "Image": "image",
    "Listy": "listy",
    "Popover": "popover",
    "QRCode": "qrcode",
    "Segmented": "segmented",
    "Statistic": "statistic",
    "Tag": "tag",
    "Timeline": "timeline",
    "Tooltip": "tooltip",
    "Tour": "tour",
    "Alert": "alert",
    "Drawer": "drawer",
    "Message": "message",
    "Modal": "modal",
    "Notification": "notification",
    "Progress": "progress",
    "Result": "result",
    "Spin": "spin",
    "Tree": "tree",
    "TreeSelect": "treeSelect",
}.items():
    for _prop in ("classNames", "styles"):
        GLOBAL_CONFIG.setdefault((_component, _prop), f"ConfigProvider.{_config_name}.{_prop}")

GLOBAL_CONFIG.update(
    {
        ("FloatButtonGroup", "closeIcon"): "ConfigProvider.floatButtonGroup.closeIcon",
        ("Breadcrumb", "dropdownIcon"): "ConfigProvider.breadcrumb.dropdownIcon",
        ("Breadcrumb", "separator"): "ConfigProvider.breadcrumb.separator",
        ("Pagination", "showSizeChanger"): "ConfigProvider.pagination.showSizeChanger",
        ("Pagination", "totalBoundaryShowSizeChanger"): "ConfigProvider.pagination.totalBoundaryShowSizeChanger",
        ("Tabs", "indicator"): "ConfigProvider.tabs.indicator",
        ("Tabs", "more"): "ConfigProvider.tabs.more",
        ("Form", "colon"): "ConfigProvider.form.colon",
        ("Form", "labelAlign"): "ConfigProvider.form.labelAlign",
        ("Form", "requiredMark"): "ConfigProvider.form.requiredMark",
        ("Form", "scrollToFirstError"): "ConfigProvider.form.scrollToFirstError",
        ("Form", "tooltip"): "ConfigProvider.form.tooltip",
        ("Form", "validateMessages"): "ConfigProvider.form.validateMessages",
        ("Form", "variant"): "ConfigProvider.form.variant",
        ("Input", "allowClear"): "ConfigProvider.input.allowClear",
        ("Input", "variant"): "ConfigProvider.input.variant",
        ("PasswordInput", "iconRender"): "ConfigProvider.inputPassword.iconRender",
        ("PasswordInput", "variant"): "ConfigProvider.inputPassword.variant",
        ("SearchInput", "searchIcon"): "ConfigProvider.inputSearch.searchIcon",
        ("SearchInput", "variant"): "ConfigProvider.inputSearch.variant",
        ("OTPInput", "variant"): "ConfigProvider.otp.variant",
        ("InputNumber", "variant"): "ConfigProvider.inputNumber.variant",
        ("Mentions", "allowClear"): "ConfigProvider.mentions.allowClear",
        ("Mentions", "variant"): "ConfigProvider.mentions.variant",
        ("TimePicker", "allowClear"): "ConfigProvider.timePicker.allowClear",
        ("TimePicker", "suffixIcon"): "ConfigProvider.timePicker.suffixIcon",
        ("TimePicker", "variant"): "ConfigProvider.timePicker.variant",
        ("Transfer", "selectionsIcon"): "ConfigProvider.transfer.selectionsIcon",
        ("Upload", "accept"): "ConfigProvider.upload.accept",
        ("Upload", "customRequest"): "ConfigProvider.upload.customRequest",
        ("Upload", "progress"): "ConfigProvider.upload.progress",
        ("Card", "variant"): "ConfigProvider.card.variant",
        ("Collapse", "expandIcon"): "ConfigProvider.collapse.expandIcon",
        ("Empty", "image"): "ConfigProvider.empty.image",
        ("Image", "fallback"): "ConfigProvider.image.fallback",
        ("Image", "preview"): "ConfigProvider.image.preview",
        ("Tag", "closeIcon"): "ConfigProvider.tag.closeIcon",
        ("Tag", "variant"): "ConfigProvider.tag.variant",
        ("Tour", "closeIcon"): "ConfigProvider.tour.closeIcon",
        ("Alert", "variant"): "ConfigProvider.alert.variant",
        ("Alert", "closable"): "ConfigProvider.alert.closable",
        ("Drawer", "className"): "ConfigProvider.drawer.className",
        ("Drawer", "closable"): "ConfigProvider.drawer.closable",
        ("Drawer", "focusable"): "ConfigProvider.drawer.focusable",
        ("Drawer", "mask"): "ConfigProvider.drawer.mask",
        ("Drawer", "style"): "ConfigProvider.drawer.style",
        ("Message", "className"): "ConfigProvider.message.className",
        ("Message", "style"): "ConfigProvider.message.style",
        ("Modal", "cancelButtonProps"): "ConfigProvider.modal.cancelButtonProps",
        ("Modal", "centered"): "ConfigProvider.modal.centered",
        ("Modal", "closable"): "ConfigProvider.modal.closable",
        ("Modal", "closeIcon"): "ConfigProvider.modal.closeIcon",
        ("Modal", "focusable"): "ConfigProvider.modal.focusable",
        ("Modal", "mask"): "ConfigProvider.modal.mask",
        ("Modal", "okButtonProps"): "ConfigProvider.modal.okButtonProps",
        ("Modal", "style"): "ConfigProvider.modal.style",
        ("Notification", "className"): "ConfigProvider.notification.className",
        ("Notification", "closeIcon"): "ConfigProvider.notification.closeIcon",
        ("Notification", "style"): "ConfigProvider.notification.style",
        ("Spin", "indicator"): "ConfigProvider.spin.indicator",
        ("TreeSelect", "switcherIcon"): "ConfigProvider.treeSelect.switcherIcon",
        ("TreeSelect", "variant"): "ConfigProvider.treeSelect.variant",
    }
)


def annotation_text(annotation: Any) -> str:
    if annotation is inspect.Parameter.empty:
        return "Any"
    text = str(annotation)
    replacements = {
        "typing.": "",
        "typing_extensions.": "",
        "<class 'str'>": "str",
        "<class 'int'>": "int",
        "<class 'float'>": "float",
        "<class 'bool'>": "bool",
        "<class 'dict'>": "dict",
        "Annotated[Union[SupportsFloat, SupportsInt, SupportsComplex], <class 'dash.types._NumberSchema'>]": "NumberType",
    }
    for source, target in replacements.items():
        text = text.replace(source, target)
    text = re.sub(r"ForwardRef\(['\"]([^'\"]+)['\"]\)", r"\1", text)
    text = re.sub(r"dash_antd_components\.[A-Za-z_][A-Za-z0-9_]*\.", "", text)
    return canonicalize_union(text.replace("NoneType", "None"))


def canonicalize_union(value: str) -> str:
    """Stabilize runtime union member order across Python hash seeds."""
    if not value.startswith("Union[") or not value.endswith("]"):
        return value
    body = value[6:-1]
    parts = []
    start = 0
    depth = 0
    for index, character in enumerate(body):
        if character in "[({":
            depth += 1
        elif character in "])}":
            depth -= 1
        elif character == "," and depth == 0:
            parts.append(body[start:index].strip())
            start = index + 1
    parts.append(body[start:].strip())
    return f"Union[{', '.join(sorted(canonicalize_union(part) for part in parts))}]"


def constructor_props(component_name: str) -> dict[str, inspect.Parameter]:
    component = getattr(dac, component_name)
    return dict(inspect.signature(component.__init__).parameters)


def category(prop: str) -> str:
    if prop in DASH_PROPS or prop.startswith("n_"):
        return "dash"
    if prop in COMMON_PROPS:
        return "common"
    return "component"


def metadata_by_component(metadata: dict[str, Any]) -> dict[str, Any]:
    return {value["displayName"]: value for value in metadata.values()}


def metadata_python_type(prop: dict[str, Any]) -> str:
    prop_type = prop.get("type", prop)
    name = prop_type.get("name")
    if name == "enum":
        values = ", ".join(item["value"] for item in prop_type.get("value", []))
        return f"Literal[{values}]" if values else "Any"
    return {
        "string": "str",
        "bool": "bool",
        "number": "int | float",
        "array": "Sequence[Any]",
        "shape": "dict[str, Any]",
        "node": "Component | Sequence[Component] | str | int | float | None",
    }.get(name, "Any")


def collect_nested_global_configs(by_component: dict[str, Any]) -> dict[str, dict[str, tuple[str, dict[str, Any]]]]:
    config_props = by_component["ConfigProvider"].get("props", {})
    component_names = {name.lower(): name for name in by_component}
    result: dict[str, dict[str, tuple[str, dict[str, Any]]]] = {}
    for config_name, config_prop in config_props.items():
        component_name = component_names.get(config_name.lower())
        nested = config_prop.get("type", {}).get("value")
        if component_name is None or not isinstance(nested, dict) or not nested:
            continue
        result[component_name] = {name: (config_name, prop) for name, prop in nested.items()}
    return result


def insert_global_only_row(rows: list[dict[str, Any]], row: dict[str, Any]) -> None:
    property_name = row["property"].lower()
    anchors = [(index, item["property"]) for index, item in enumerate(rows) if property_name.startswith(item["property"].lower())]
    insert_at = max(anchors, key=lambda item: len(item[1]))[0] + 1 if anchors else len(rows)
    rows.insert(insert_at, row)


def resolve_effective_default(component_name: str, prop_name: str, metadata_default: str | None = None) -> str:
    persisted_props = PERSISTED_PROPS_BY_COMPONENT.get(component_name)
    if prop_name == "persisted_props" and persisted_props is not None:
        return repr(list(persisted_props))
    if prop_name == "persistence_type" and persisted_props is not None:
        return "'local'"
    return EFFECTIVE_DEFAULTS.get(component_name, {}).get(prop_name, metadata_default or "-")


def build_api_index() -> dict[str, Any]:
    raw = METADATA_PATH.read_bytes()
    metadata = json.loads(raw)
    by_component = metadata_by_component(metadata)
    nested_global_configs = collect_nested_global_configs(by_component)
    exported = set(dac.__all__)
    catalogued = set(COMPONENT_TO_PAGE)
    metadata_names = set(by_component)

    errors = []
    if exported != catalogued:
        errors.append(f"catalog mismatch missing={sorted(exported - catalogued)} extra={sorted(catalogued - exported)}")
    if exported != metadata_names:
        errors.append(f"metadata mismatch missing={sorted(exported - metadata_names)} extra={sorted(metadata_names - exported)}")
    if errors:
        raise RuntimeError("; ".join(errors))

    components: dict[str, Any] = {}
    for component_name in sorted(exported):
        component_metadata = by_component[component_name]
        parameters = constructor_props(component_name)
        rows = []
        global_props = nested_global_configs.get(component_name, {})
        for prop_name, prop in component_metadata.get("props", {}).items():
            if prop_name in INTERNAL_PROPS or prop_name in API_OMITTED_PROPS or prop_name not in parameters:
                continue
            parameter = parameters[prop_name]
            metadata_default = prop.get("defaultValue", {}).get("value")
            effective_default = resolve_effective_default(component_name, prop_name, metadata_default)
            constructor_default = "required" if parameter.default is inspect.Parameter.empty else repr(parameter.default)
            rows.append(
                {
                    "property": prop_name,
                    "description": re.sub(r"\s+", " ", prop.get("description", "")).strip() or "-",
                    "python_type": annotation_text(parameter.annotation),
                    "react_type": prop.get("type", {}).get("raw") or prop.get("type", {}).get("name", "any"),
                    "required": bool(prop.get("required")),
                    "constructor_default": constructor_default,
                    "effective_default": effective_default,
                    "category": category(prop_name),
                    "version": ANTD_VERSIONS.get((component_name, prop_name), "-"),
                    "global_config": (
                        f"ConfigProvider.{global_props[prop_name][0]}.{prop_name}"
                        if prop_name in global_props
                        else GLOBAL_CONFIG.get((component_name, prop_name), "-")
                    ),
                    "deprecated": "deprecated" in prop.get("description", "").lower(),
                }
            )
        direct_props = {row["property"] for row in rows}
        for prop_name, (config_name, prop) in global_props.items():
            if prop_name in direct_props:
                continue
            insert_global_only_row(
                rows,
                {
                    "property": prop_name,
                    "description": re.sub(r"\s+", " ", prop.get("description", "")).strip() or "-",
                    "python_type": metadata_python_type(prop),
                    "react_type": prop.get("raw") or prop.get("name", "any"),
                    "required": bool(prop.get("required")),
                    "constructor_default": f"not a {component_name} argument",
                    "effective_default": resolve_effective_default(component_name, prop_name),
                    "category": "config",
                    "version": ANTD_VERSIONS.get((component_name, prop_name), "-"),
                    "global_config": f"ConfigProvider.{config_name}.{prop_name}",
                    "deprecated": "deprecated" in prop.get("description", "").lower(),
                },
            )
        components[component_name] = {
            "description": component_metadata.get("description") or component_name,
            "page": COMPONENT_TO_PAGE[component_name],
            "props": rows,
        }

    return {
        "schema_version": SCHEMA_VERSION,
        "metadata_sha256": hashlib.sha256(raw).hexdigest(),
        "components": components,
    }


def frontmatter(page_spec) -> str:
    components = ", ".join(page_spec.components)
    subgroup = f"subgroup: {page_spec.subgroup}\n" if page_spec.subgroup else ""
    parent = f"parent: {page_spec.parent}\n" if page_spec.parent else ""
    package = f"package: {page_spec.package}\n" if page_spec.package != "dash-antd-components" else ""
    return (
        "---\n"
        f"key: {page_spec.key}\n"
        f"title: {page_spec.title}\n"
        f"category: {page_spec.category}\n"
        f"order: {page_spec.order}\n"
        f"icon: {page_spec.icon}\n"
        f"{subgroup}"
        f"{parent}"
        f"components: [{components}]\n"
        f"{package}"
        "---\n"
    )


def skeleton(page_spec) -> str:
    api_directive = ",".join(page_spec.components)
    component = f"`{page_spec.components[0]}` Dash 组件" if page_spec.components else "API 主题"
    return (
        frontmatter(page_spec)
        + f"\n# {page_spec.title}\n\n"
        + f"{CATEGORY_TITLES[page_spec.category]}中的 {component}。\n\n"
        + "## 代码演示\n\n"
        + "<!-- empty-demo -->\n\n"
        + (f"## API\n\n<!-- api:{api_directive} -->\n" if api_directive else "")
    )


def ensure_markdown_pages() -> list[Path]:
    created = []
    for page_spec in PAGES:
        path = MARKDOWN_PATH / page_spec.category / f"{page_spec.key}.md"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(skeleton(page_spec), encoding="utf-8")
        created.append(path)
    return created


def bundle_without_demo_functions(source: str) -> str:
    """Remove the generated registry while preserving the handwritten bundle."""
    has_start = DEMO_FUNCTIONS_START in source
    has_end = DEMO_FUNCTIONS_END in source
    if has_start != has_end:
        raise RuntimeError("src/assets/js/bundle.js has an incomplete generated demo function section")
    if not has_start:
        return source

    before, remainder = source.split(DEMO_FUNCTIONS_START, 1)
    _, after = remainder.split(DEMO_FUNCTIONS_END, 1)
    return "\n".join(part for part in (before.rstrip(), after.lstrip()) if part).rstrip() + "\n"


def render_demo_function_bundle(source: str) -> str:
    """Generate browser function registrations used by documentation examples."""
    from ..layouts.registry import DEMOS
    from ..layouts.spec import (
        FUNCTION_REFERENCE,
        JAVASCRIPT_ASSIGNMENT,
        focused_javascript_source,
        normalize_javascript_function_registrations,
    )

    base = normalize_javascript_function_registrations(bundle_without_demo_functions(source))
    registered = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(base)}
    page_categories = {page.key: page.category for page in PAGES}
    target_demos = {
        demo_id: demo for demo_id, demo in DEMOS.items() if page_categories.get(demo.page) in DEMO_FUNCTION_CATEGORIES
    }
    referenced = {
        match.group("reference") for demo in target_demos.values() for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }
    missing = referenced - registered
    emitted: set[str] = set()
    sections = []

    for demo_id, demo in sorted(target_demos.items()):
        demo_references = {match.group("reference") for match in FUNCTION_REFERENCE.finditer(demo.python_source)}
        selected = (demo_references & missing) - emitted
        if not selected:
            continue

        synthetic_source = "\n".join(f'{{"function": "{reference}"}}' for reference in sorted(selected))
        javascript = normalize_javascript_function_registrations(
            focused_javascript_source(demo.javascript_source, synthetic_source)
        )
        if EARLY_LIBRARY_CAPTURE.search(javascript):
            raise RuntimeError(f"{demo_id} captures dash_antd_components before the component bundle loads")
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(javascript)}
        unresolved = selected - definitions
        if unresolved:
            raise RuntimeError(f"{demo_id} references functions not defined in its JavaScript source: {sorted(unresolved)}")

        emitted.update(definitions)
        sections.append(f"// {demo_id}\n(function () {{\n{javascript}\n}})();")

    unresolved = missing - emitted
    if unresolved:
        raise RuntimeError(f"Documentation functions are missing from src/assets/js/bundle.js: {sorted(unresolved)}")

    generated = "\n\n".join(sections)
    registry = f"{DEMO_FUNCTIONS_START}\n{generated}\n{DEMO_FUNCTIONS_END}"
    return f"{registry}\n\n{base.lstrip()}"


def generate_demo_functions() -> None:
    source = BUNDLE_PATH.read_text(encoding="utf-8")
    BUNDLE_PATH.write_text(render_demo_function_bundle(source), encoding="utf-8")


def validate_demo_function_registry(bundle: str, references: set[str]) -> None:
    """Execute the browser registrations and verify every example reference is callable."""
    node = shutil.which("node")
    if node is None:
        raise RuntimeError("Node.js is required to validate documentation Function Props")
    script = r"""
const vm = require('node:vm');
const payload = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
const window = {
    addEventListener() {},
    dash_clientside: {},
    localStorage: { getItem() { return null; } },
};
const document = {
    addEventListener() {},
    documentElement: { dataset: {} },
    querySelector() { return null; },
};
vm.runInNewContext(payload.bundle, { window, document, React: {}, console }, { timeout: 2000 });
const missing = payload.references.filter((reference) => {
    let current = window.dashAntdFunctions;
    for (const segment of reference.split('.')) {
        if (!current || !Object.hasOwn(current, segment)) return true;
        current = current[segment];
    }
    return typeof current !== 'function';
});
if (missing.length) throw new Error(`Documentation Function Props are not callable: ${missing.join(', ')}`);
"""
    result = subprocess.run(  # noqa: S603
        [node, "-e", script],
        input=json.dumps({"bundle": bundle, "references": sorted(references)}),
        capture_output=True,
        text=True,
        check=False,
    )
    if result.returncode:
        raise RuntimeError(result.stderr.strip() or "Documentation Function Props validation failed")


def collect_docs_function_references() -> set[str]:
    """Find literal Function Props in layouts, callbacks, and documentation utilities."""
    references: set[str] = set()
    for path in (DOCS_ROOT / "src").rglob("*.py"):
        tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
        for node in ast.walk(tree):
            if not isinstance(node, ast.Dict):
                continue
            for key, value in zip(node.keys, node.values, strict=True):
                if not isinstance(key, ast.Constant) or key.value != "function":
                    continue
                if not isinstance(value, ast.Constant) or not isinstance(value.value, str):
                    raise RuntimeError(f"Function Props reference must be a literal string: {path}:{node.lineno}")
                references.add(value.value)
    return references


def generate() -> None:
    ensure_markdown_pages()
    API_PATH.parent.mkdir(parents=True, exist_ok=True)
    api_index = build_api_index()
    API_PATH.write_text(
        json.dumps(api_index, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    generate_demo_functions()


def check() -> None:
    missing = [page.key for page in PAGES if not (MARKDOWN_PATH / page.category / f"{page.key}.md").exists()]
    if missing:
        raise RuntimeError(f"Missing Markdown pages: {missing}")
    api_index = build_api_index()
    expected = json.dumps(api_index, ensure_ascii=False, indent=2, sort_keys=True) + "\n"
    actual = API_PATH.read_text(encoding="utf-8") if API_PATH.exists() else ""
    if actual != expected:
        actual_lines = actual.splitlines()
        expected_lines = expected.splitlines()
        mismatch = next(
            (
                index
                for index, (actual_line, expected_line) in enumerate(zip(actual_lines, expected_lines, strict=False), start=1)
                if actual_line != expected_line
            ),
            min(len(actual_lines), len(expected_lines)) + 1,
        )
        raise RuntimeError(
            f"src/resources/generated/api.json is stale at line {mismatch}; "
            f"actual={actual_lines[mismatch - 1 : mismatch]!r} "
            f"expected={expected_lines[mismatch - 1 : mismatch]!r}; "
            "run python -m src.utils.docgen generate"
        )

    bundle = BUNDLE_PATH.read_text(encoding="utf-8")
    expected_bundle = render_demo_function_bundle(bundle)
    if bundle != expected_bundle:
        raise RuntimeError("src/assets/js/bundle.js demo function registry is stale; run python -m src.utils.docgen generate")

    from ..layouts.registry import DEMOS
    from ..layouts.spec import FUNCTION_REFERENCE

    demo_references = {
        match.group("reference") for demo in DEMOS.values() for match in FUNCTION_REFERENCE.finditer(demo.python_source)
    }
    validate_demo_function_registry(bundle, demo_references | collect_docs_function_references())


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("generate", "check"), nargs="?", default="generate")
    args = parser.parse_args()
    generate() if args.command == "generate" else check()


if __name__ == "__main__":
    main()
