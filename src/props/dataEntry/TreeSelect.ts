/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import {
    AllowClearConfig,
    AutoFocusProps,
    DashNode,
    DisabledProps,
    FunctionProps,
    SemanticDOMProps,
} from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, JSONValue, OpenStateProps } from "props/shared/antd";

export interface TreeSelectProps
    extends
        AntdComponentProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OpenStateProps,
        SemanticDOMProps {
    /** Tree node data with globally unique values. Use title, value, key, children and optional disabled, disableCheckbox, selectable, checkable, isLeaf or icon fields. */
    treeData?: any;
    /** Placeholder text. */
    placeholder?: string;
    /** Enable multiple selection. Automatically enabled by treeCheckable. Default: false. */
    multiple?: boolean;
    /** Enable search or configure filtering and controlled search text. Defaults to false for single selection and true for multiple selection. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              filterTreeNode?: boolean | FunctionProps;
              searchValue?: string;
              treeNodeFilterProp?: string;
              onSearch?: FunctionProps;
          };
    /** Tree checkable mode. */
    treeCheckable?: boolean;
    /** Whether the selected value can be cleared. */
    allowClear?: boolean | AllowClearConfig;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether the popup is initially open. */
    defaultOpen?: boolean;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Custom label, value and children field names for treeData. */
    fieldNames?: { label?: string; value?: string; children?: string };
    /** Return {value, label, halfChecked} objects instead of raw values. Forced to true by treeCheckStrictly. Default: false. */
    labelInValue?: boolean;
    /** Set true to publish loadedNode and wait for a Dash treeData update, or provide a named async browser loader. False disables loading. Loading is not triggered while searching. */
    loadData?: boolean | FunctionProps;
    /** Maximum selected items in multiple mode. Ineffective with SHOW_PARENT, or SHOW_ALL without treeCheckStrictly. */
    maxCount?: number;
    /** Height of the virtualized popup list. */
    listHeight?: number;
    /** Maximum visible tags. The responsive mode has a rendering performance cost. */
    maxTagCount?: number | "responsive";
    /** Content rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode | FunctionProps;
    /** Maximum text length for each selected tag. */
    maxTagTextLength?: number;
    /** Content displayed when no tree node matches. */
    notFoundContent?: React.ReactNode;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Content rendered before the selector value. */
    prefix?: React.ReactNode;
    /** TreeSelect size. */
    size?: "small" | "medium" | "large";
    /** Match the selector width or set a numeric popup width. False also disables virtual scrolling. Default: true. */
    popupMatchSelectWidth?: boolean | number;
    /** Named function used to render popup content. */
    popupRender?: FunctionProps;
    /** Checked-node display strategy: SHOW_ALL includes parents, SHOW_PARENT collapses fully checked descendants, SHOW_CHILD shows leaves. Default: SHOW_CHILD. */
    showCheckedStrategy?: "SHOW_PARENT" | "SHOW_ALL" | "SHOW_CHILD";
    /** Custom selector suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom tree switcher icon or named function receiving the tree node props. */
    switcherIcon?: React.ReactNode | FunctionProps;
    /** Named function used to render selected tags. */
    tagRender?: FunctionProps;
    /** Validation status. */
    status?: "error" | "warning";
    /** Make parent and child checks independent and force labelInValue to true. Default: false. */
    treeCheckStrictly?: boolean;
    /** Action that expands a tree node. */
    treeExpandAction?: false | "click" | "doubleClick";
    /** Controlled keys of asynchronously loaded nodes. Updated after loadData completes. */
    treeLoadedKeys?: Array<string | number>;
    /** Use flat {id, pId, value, title} treeData, optionally mapping id, pId and rootPId. Default: false. */
    treeDataSimpleMode?: boolean | { id?: string; pId?: string; rootPId?: string | number | null };
    /** Whether all tree nodes are expanded initially. */
    treeDefaultExpandAll?: boolean;
    /** Tree node keys expanded initially. */
    treeDefaultExpandedKeys?: any[];
    /** Controlled expanded tree node keys. */
    treeExpandedKeys?: any[];
    /** Show icons configured on treeData nodes. No default node icon is provided. Default: false. */
    treeIcon?: boolean;
    /** Show connecting lines, optionally configuring showLeafIcon. Default: false. */
    treeLine?: boolean | { showLeafIcon?: boolean | React.ReactNode | FunctionProps };
    /** Tree node field used as the selected label. */
    treeNodeLabelProp?: string;
    /** Named function reference used to render tree node titles. */
    treeTitleRender?: FunctionProps;
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Selected labels emitted by the latest change. */
    selectedLabels?: JSONValue;
    /** Additional metadata emitted by the latest change. */
    changeExtra?: JSONValue;
    /** Value emitted by the latest select event. */
    selectedValue?: JSONValue;
    /** Node emitted by the latest select event. */
    selectedNode?: JSONValue;
    /** Additional metadata emitted by the latest select event. */
    selectExtra?: JSONValue;
    /** Latest search text published to Dash. Control search text through showSearch.searchValue instead. */
    searchValue?: string;
    /** Tree node whose expansion most recently requested asynchronous loading. */
    loadedNode?: JSONValue;
}
