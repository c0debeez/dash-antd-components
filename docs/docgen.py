"""Generate compact API documentation from Dash component metadata."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import re
from pathlib import Path
from typing import Any

import dash_antd_components as dac

from .catalog import CATEGORY_TITLES, COMPONENT_TO_PAGE, PAGES
from .persistence import PERSISTED_PROPS_BY_COMPONENT

ROOT = Path(__file__).resolve().parents[1]
DOCS_ROOT = Path(__file__).resolve().parent
METADATA_PATH = ROOT / "dash_antd_components" / "metadata.json"
API_PATH = DOCS_ROOT / "_generated" / "api.json"
BUNDLE_PATH = ROOT / "assets" / "bundle.js"
SCHEMA_VERSION = 2

DEMO_FUNCTIONS_START = "/* BEGIN GENERATED DEMO FUNCTIONS */"
DEMO_FUNCTIONS_END = "/* END GENERATED DEMO FUNCTIONS */"
DEMO_FUNCTION_CATEGORIES = frozenset({"general", "data-entry", "data-display", "feedback", "other", "extensions"})

INTERNAL_PROPS = {"setProps", "loading_state"}
API_OMITTED_PROPS = {"dir", "hidden", "lang", "role", "tabIndex"}
DASH_PROPS = {
    "id",
    "key",
    "n_clicks",
    "n_changes",
    "n_searches",
    "n_confirms",
    "n_cancels",
    "n_clears",
    "n_change_completes",
    "n_deselects",
    "n_downloads",
    "n_finish_failed",
    "n_focus",
    "n_blur",
    "n_submit",
    "n_submits",
    "n_steps",
    "n_selects",
    "n_popup_scrolls",
    "n_previews",
    "n_scrolls",
    "n_selection_changes",
    "n_form_changes",
    "n_form_finishes",
    "n_visible_changes",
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
        "n_changes": "0",
        "n_searches": "0",
        "n_selects": "0",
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
        "notFoundContent": "'Not Found'",
        "placement": "'bottomLeft'",
        "showCheckedStrategy": "'SHOW_PARENT'",
        "showSearch": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "n_changes": "0",
        "n_clears": "0",
        "n_searches": "0",
    },
    "CascaderPanel": {
        "disabled": "False",
        "expandTrigger": "'click'",
        "multiple": "False",
        "n_changes": "0",
    },
    "Checkbox": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
        "indeterminate": "False",
        "n_blur": "0",
        "n_changes": "0",
        "n_focus": "0",
    },
    "CheckboxGroup": {
        "defaultValue": "[]",
        "disabled": "False",
        "options": "[]",
        "value": "[]",
        "n_changes": "0",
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
        "n_changes": "0",
        "n_change_completes": "0",
        "n_clears": "0",
    },
    "DatePicker": {
        "allowClear": "True",
        "autoFocus": "False",
        "disabled": "False",
        "inputReadOnly": "False",
        "locale": "'zh-cn'",
        "multiple": "False",
        "order": "True",
        "picker": "'date'",
        "placement": "'bottomLeft'",
        "preserveInvalidOnBlur": "False",
        "showNow": "True",
        "showWeek": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "n_changes": "0",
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
        "n_changes": "0",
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
        "size": "'medium'",
        "validateTrigger": "'onChange'",
        "variant": "'outlined'",
        "n_finish_failed": "0",
        "n_submits": "0",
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
    "FormErrorList": {"visible": "True", "n_visible_changes": "0"},
    "FormProvider": {"n_form_changes": "0", "n_form_finishes": "0"},
    "Input": {
        "allowClear": "False",
        "disabled": "False",
        "readOnly": "False",
        "showCount": "False",
        "size": "'medium'",
        "type": "'text'",
        "variant": "'outlined'",
        "n_blur": "0",
        "n_changes": "0",
        "n_clears": "0",
        "n_submit": "0",
    },
    "SearchInput": {
        "allowClear": "False",
        "enterButton": "False",
        "loading": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "n_changes": "0",
        "n_searches": "0",
    },
    "TextAreaInput": {
        "allowClear": "False",
        "readOnly": "False",
        "showCount": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "n_changes": "0",
        "n_clears": "0",
    },
    "PasswordInput": {
        "action": "'click'",
        "visibilityToggle": "True",
        "visible": "False",
        "n_changes": "0",
        "n_visible_changes": "0",
    },
    "OTPInput": {
        "length": "6",
        "mask": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "n_changes": "0",
    },
    "InputNumber": {
        "changeOnBlur": "True",
        "changeOnWheel": "False",
        "controls": "True",
        "disabled": "False",
        "keyboard": "True",
        "mode": "'input'",
        "size": "'medium'",
        "step": "1",
        "stringMode": "False",
        "variant": "'outlined'",
        "n_blur": "0",
        "n_changes": "0",
        "n_steps": "0",
        "n_submit": "0",
    },
    "Mentions": {
        "allowClear": "False",
        "autoFocus": "False",
        "disabled": "False",
        "loading": "False",
        "placement": "'bottom'",
        "prefix": "'@'",
        "readOnly": "False",
        "rows": "1",
        "size": "'medium'",
        "split": "' '",
        "variant": "'outlined'",
        "n_changes": "0",
        "n_clears": "0",
        "n_searches": "0",
        "n_selects": "0",
    },
    "Radio": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
        "n_changes": "0",
    },
    "RadioGroup": {
        "block": "False",
        "buttonStyle": "'outline'",
        "disabled": "False",
        "optionType": "'default'",
        "orientation": "'horizontal'",
        "size": "'medium'",
        "n_changes": "0",
    },
    "Rate": {
        "allowClear": "True",
        "allowHalf": "False",
        "autoFocus": "False",
        "count": "5",
        "defaultValue": "0",
        "disabled": "False",
        "hoverValue": "0",
        "keyboard": "True",
        "size": "'medium'",
        "n_blur": "0",
        "n_changes": "0",
        "n_focus": "0",
    },
    "Select": {
        "allowClear": "False",
        "autoClearSearchValue": "True",
        "defaultActiveFirstOption": "True",
        "defaultOpen": "False",
        "disabled": "False",
        "labelInValue": "False",
        "listHeight": "256",
        "loading": "False",
        "maxTagCount": "responsive",
        "placement": "'bottomLeft'",
        "popupMatchSelectWidth": "True",
        "showSearch": "False",
        "size": "'medium'",
        "variant": "'outlined'",
        "virtual": "True",
        "n_changes": "0",
        "n_clears": "0",
        "n_deselects": "0",
        "n_searches": "0",
        "n_selects": "0",
    },
    "Slider": {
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
        "n_change_completes": "0",
        "n_changes": "0",
    },
    "Switch": {
        "checked": "False",
        "defaultChecked": "False",
        "disabled": "False",
        "loading": "False",
        "size": "'medium'",
        "n_blur": "0",
        "n_changes": "0",
        "n_clicks": "0",
        "n_focus": "0",
    },
    "TimePicker": {
        "allowClear": "True",
        "changeOnScroll": "False",
        "disabled": "False",
        "hideDisabledOptions": "False",
        "inputReadOnly": "False",
        "needConfirm": "False",
        "open": "False",
        "placement": "'bottomLeft'",
        "showNow": "True",
        "size": "'medium'",
        "use12Hours": "False",
        "variant": "'outlined'",
        "n_changes": "0",
        "n_clears": "0",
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
        "n_changes": "0",
        "n_clears": "0",
    },
    "Transfer": {
        "actions": "['>', '<']",
        "dataSource": "[]",
        "disabled": "False",
        "oneWay": "False",
        "pagination": "False",
        "selectedKeys": "[]",
        "showSearch": "False",
        "showSelectAll": "True",
        "targetKeys": "[]",
        "n_changes": "0",
        "n_scrolls": "0",
        "n_searches": "0",
        "n_selection_changes": "0",
    },
    "TreeSelect": {
        "allowClear": "False",
        "disabled": "False",
        "listHeight": "256",
        "multiple": "False",
        "popupMatchSelectWidth": "True",
        "showCheckedStrategy": "'SHOW_CHILD'",
        "treeCheckable": "False",
        "treeCheckStrictly": "False",
        "treeData": "[]",
        "treeDataSimpleMode": "False",
        "treeDefaultExpandAll": "False",
        "treeExpandAction": "False",
        "treeIcon": "False",
        "treeLine": "False",
        "variant": "'outlined'",
        "virtual": "True",
        "n_changes": "0",
        "n_clears": "0",
        "n_expands": "0",
        "n_loads": "0",
        "n_popup_scrolls": "0",
        "n_searches": "0",
        "n_selects": "0",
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
        "listType": "'text'",
        "multiple": "False",
        "name": "'file'",
        "openFileDialogOnClick": "True",
        "pastable": "False",
        "showUploadList": "True",
        "withCredentials": "False",
        "n_changes": "0",
        "n_downloads": "0",
        "n_drops": "0",
        "n_previews": "0",
        "n_removes": "0",
    },
    "UploadDragger": {
        "directory": "False",
        "disabled": "False",
        "listType": "'text'",
        "multiple": "False",
        "name": "'file'",
        "openFileDialogOnClick": "True",
        "pastable": "False",
        "showUploadList": "True",
        "withCredentials": "False",
        "n_changes": "0",
        "n_downloads": "0",
        "n_drops": "0",
        "n_previews": "0",
        "n_removes": "0",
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
        "n_changes": "0",
    },
    "Breadcrumb": {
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
        "n_selects": "0",
    },
    "Menu": {
        "forceSubMenuRender": "False",
        "inlineIndent": "24",
        "mode": "'vertical'",
        "multiple": "False",
        "selectable": "True",
        "subMenuCloseDelay": "0.1",
        "subMenuOpenDelay": "0",
        "theme": "'light'",
        "triggerSubMenuAction": "'hover'",
        "popupContainer": "document.body",
        "n_clicks": "0",
        "n_selects": "0",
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
        "n_changes": "0",
        "n_page_size_changes": "0",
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
        "n_changes": "0",
    },
    "Tabs": {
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
        "n_changes": "0",
        "n_clicks": "0",
        "n_edits": "0",
        "n_scrolls": "0",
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
    "SkeletonAvatar": {
        "active": "False",
        "shape": "'circle'",
        "size": "'medium'",
    },
    "SkeletonButton": {
        "active": "False",
        "block": "False",
        "shape": "'default'",
        "size": "'medium'",
    },
    "SkeletonInput": {
        "active": "False",
        "block": "False",
        "size": "'medium'",
    },
    "SkeletonImage": {"active": "False"},
    "SkeletonNode": {"active": "False"},
    "Button": {
        "autoInsertSpace": "True",
        "block": "False",
        "color": "'primary' when variant='solid', otherwise 'default'",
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
    "GridBreakpoint": {
        "refreshOnChange": "True",
        "screens": "{}",
        "activeBreakpoints": "[]",
        "n_changes": "0",
    },
    "Sider": {
        "collapsedWidth": "80",
        "collapsible": "False",
        "defaultCollapsed": "False",
        "reverseArrow": "False",
        "theme": "'dark'",
        "width": "200",
        "n_collapses": "0",
        "n_breakpoints": "0",
    },
    "Masonry": {
        "columns": "3",
        "gutter": "0",
        "fresh": "False",
        "layout": "[]",
        "n_layout_changes": "0",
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
        "n_resizes": "0",
        "n_collapses": "0",
        "n_dragger_double_clicks": "0",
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
    ("ColorPicker", "destroyTooltipOnHide"): "deprecated",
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
    ("Breadcrumb", "routes"): "5.3.0 (deprecated)",
    ("Breadcrumb", "styles"): "6.0.0",
    ("Dropdown", "autoAdjustOverflow"): "5.2.0",
    ("Dropdown", "classNames"): "6.0.0",
    ("Dropdown", "destroyOnHidden"): "5.25.0",
    ("Dropdown", "overlayClassName"): "deprecated",
    ("Dropdown", "overlayStyle"): "deprecated",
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
    ("Button", "iconPosition"): "5.17.0 (deprecated)",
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
    ("Space", "direction"): "4.1.0 (deprecated)",
    ("Space", "separator"): "4.7.0",
    ("Space", "size"): "array: 4.9.0",
    ("Space", "split"): "4.7.0 (deprecated)",
    ("Space", "wrap"): "4.9.0",
    ("CompactSpace", "block"): "4.24.0",
    ("CompactSpace", "direction"): "4.24.0 (deprecated)",
    ("CompactSpace", "size"): "4.24.0",
    ("AddonSpace", "children"): "5.29.0",
    ("Splitter", "classNames"): "6.0.0",
    ("Splitter", "collapsible"): "6.4.0",
    ("Splitter", "collapsibleIcon"): "6.0.0 (deprecated)",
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
    ("Pagination", "classNames"): "6.0.0",
    ("Pagination", "showSizeChanger"): "4.21.0; SelectProps: 5.21.0",
    ("Pagination", "styles"): "6.0.0",
    ("Pagination", "totalBoundaryShowSizeChanger"): "6.2.0",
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
}


def _annotation_text(annotation: Any) -> str:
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
    return _canonicalize_union(text.replace("NoneType", "None"))


def _canonicalize_union(value: str) -> str:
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
    return f"Union[{', '.join(sorted(_canonicalize_union(part) for part in parts))}]"


def _constructor_props(component_name: str) -> dict[str, inspect.Parameter]:
    component = getattr(dac, component_name)
    return dict(inspect.signature(component.__init__).parameters)


def _category(prop: str) -> str:
    if prop in DASH_PROPS or prop.startswith("n_"):
        return "dash"
    if prop in COMMON_PROPS:
        return "common"
    return "component"


def _metadata_by_component(metadata: dict[str, Any]) -> dict[str, Any]:
    return {value["displayName"]: value for value in metadata.values()}


def _metadata_python_type(prop: dict[str, Any]) -> str:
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


def _nested_global_configs(by_component: dict[str, Any]) -> dict[str, dict[str, tuple[str, dict[str, Any]]]]:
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


def _insert_global_only_row(rows: list[dict[str, Any]], row: dict[str, Any]) -> None:
    property_name = row["property"].lower()
    anchors = [(index, item["property"]) for index, item in enumerate(rows) if property_name.startswith(item["property"].lower())]
    insert_at = max(anchors, key=lambda item: len(item[1]))[0] + 1 if anchors else len(rows)
    rows.insert(insert_at, row)


def _effective_default(component_name: str, prop_name: str, metadata_default: str | None = None) -> str:
    persisted_props = PERSISTED_PROPS_BY_COMPONENT.get(component_name)
    if prop_name == "persisted_props" and persisted_props is not None:
        return repr(list(persisted_props))
    if prop_name == "persistence_type" and persisted_props is not None:
        return "'local'"
    return EFFECTIVE_DEFAULTS.get(component_name, {}).get(prop_name, metadata_default or "-")


def build_api_index() -> dict[str, Any]:
    raw = METADATA_PATH.read_bytes()
    metadata = json.loads(raw)
    by_component = _metadata_by_component(metadata)
    nested_global_configs = _nested_global_configs(by_component)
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
        parameters = _constructor_props(component_name)
        rows = []
        global_props = nested_global_configs.get(component_name, {})
        for prop_name, prop in component_metadata.get("props", {}).items():
            if prop_name in INTERNAL_PROPS or prop_name in API_OMITTED_PROPS or prop_name not in parameters:
                continue
            parameter = parameters[prop_name]
            metadata_default = prop.get("defaultValue", {}).get("value")
            effective_default = _effective_default(component_name, prop_name, metadata_default)
            constructor_default = "required" if parameter.default is inspect.Parameter.empty else repr(parameter.default)
            rows.append(
                {
                    "property": prop_name,
                    "description": re.sub(r"\s+", " ", prop.get("description", "")).strip() or "-",
                    "python_type": _annotation_text(parameter.annotation),
                    "react_type": prop.get("type", {}).get("raw") or prop.get("type", {}).get("name", "any"),
                    "required": bool(prop.get("required")),
                    "constructor_default": constructor_default,
                    "effective_default": effective_default,
                    "category": _category(prop_name),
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
            _insert_global_only_row(
                rows,
                {
                    "property": prop_name,
                    "description": re.sub(r"\s+", " ", prop.get("description", "")).strip() or "-",
                    "python_type": _metadata_python_type(prop),
                    "react_type": prop.get("raw") or prop.get("name", "any"),
                    "required": bool(prop.get("required")),
                    "constructor_default": f"not a {component_name} argument",
                    "effective_default": _effective_default(component_name, prop_name),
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


def _frontmatter(page_spec) -> str:
    components = ", ".join(page_spec.components)
    return (
        "---\n"
        f"key: {page_spec.key}\n"
        f"title: {page_spec.title}\n"
        f"category: {page_spec.category}\n"
        f"order: {page_spec.order}\n"
        f"icon: {page_spec.icon}\n"
        f"components: [{components}]\n"
        "---\n"
    )


def _skeleton(page_spec) -> str:
    api_directive = ",".join(page_spec.components)
    return (
        _frontmatter(page_spec)
        + f"\n# {page_spec.title}\n\n"
        + f"{CATEGORY_TITLES[page_spec.category]}中的 `{page_spec.components[0]}` Dash 组件。\n\n"
        + "## 代码演示\n\n"
        + "<!-- empty-demo -->\n\n"
        + "## API\n\n"
        + f"<!-- api:{api_directive} -->\n"
    )


def ensure_markdown_pages() -> list[Path]:
    created = []
    for page_spec in PAGES:
        path = DOCS_ROOT / page_spec.category / f"{page_spec.key}.md"
        if path.exists():
            continue
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(_skeleton(page_spec), encoding="utf-8")
        created.append(path)
    return created


def _bundle_without_demo_functions(source: str) -> str:
    """Remove the generated registry while preserving the handwritten bundle."""
    has_start = DEMO_FUNCTIONS_START in source
    has_end = DEMO_FUNCTIONS_END in source
    if has_start != has_end:
        raise RuntimeError("assets/bundle.js has an incomplete generated demo function section")
    if not has_start:
        return source

    before, remainder = source.split(DEMO_FUNCTIONS_START, 1)
    _, after = remainder.split(DEMO_FUNCTIONS_END, 1)
    return "\n".join(part for part in (before.rstrip(), after.lstrip()) if part).rstrip() + "\n"


def _render_demo_function_bundle(source: str) -> str:
    """Generate browser function registrations used by documentation examples."""
    from .examples import DEMOS
    from .examples.spec import (
        FUNCTION_REFERENCE,
        JAVASCRIPT_ASSIGNMENT,
        _focused_javascript_source,
        normalize_javascript_function_registrations,
    )

    base = normalize_javascript_function_registrations(_bundle_without_demo_functions(source))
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
            _focused_javascript_source(demo.javascript_source, synthetic_source)
        )
        definitions = {match.group("reference") for match in JAVASCRIPT_ASSIGNMENT.finditer(javascript)}
        unresolved = selected - definitions
        if unresolved:
            raise RuntimeError(f"{demo_id} references functions not defined in its JavaScript source: {sorted(unresolved)}")

        emitted.update(definitions)
        sections.append(f"// {demo_id}\n(function () {{\n{javascript}\n}})();")

    unresolved = missing - emitted
    if unresolved:
        raise RuntimeError(f"Documentation functions are missing from assets/bundle.js: {sorted(unresolved)}")

    generated = "\n\n".join(sections)
    registry = f"{DEMO_FUNCTIONS_START}\n{generated}\n{DEMO_FUNCTIONS_END}"
    return f"{registry}\n\n{base.lstrip()}"


def generate_demo_functions() -> None:
    source = BUNDLE_PATH.read_text(encoding="utf-8")
    BUNDLE_PATH.write_text(_render_demo_function_bundle(source), encoding="utf-8")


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
    missing = [page.key for page in PAGES if not (DOCS_ROOT / page.category / f"{page.key}.md").exists()]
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
            f"docs/_generated/api.json is stale at line {mismatch}; "
            f"actual={actual_lines[mismatch - 1 : mismatch]!r} "
            f"expected={expected_lines[mismatch - 1 : mismatch]!r}; "
            "run python -m docs.docgen generate"
        )

    bundle = BUNDLE_PATH.read_text(encoding="utf-8")
    expected_bundle = _render_demo_function_bundle(bundle)
    if bundle != expected_bundle:
        raise RuntimeError("assets/bundle.js demo function registry is stale; run python -m docs.docgen generate")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("generate", "check"), nargs="?", default="generate")
    args = parser.parse_args()
    generate() if args.command == "generate" else check()


if __name__ == "__main__":
    main()
