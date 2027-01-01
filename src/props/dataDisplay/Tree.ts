import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface TreeProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Set a field to false to omit its full records from future events. Keys and controlled state remain available. Both fields default to true. */
    eventData?: { selectedNodes?: boolean; checkedNodes?: boolean };
    /** Use directory icons and directory selection behavior. Default: false */
    directory?: boolean;
    /** How directory nodes expand. Defaults to click in directory mode. */
    expandAction?: false | "click" | "doubleClick";
    /** Whether to allow dropping on the node */
    allowDrop?: FunctionProps;
    /** Whether to automatically expand a parent treeNode */
    autoExpandParent?: boolean;
    /** Whether treeNode fill remaining horizontal space */
    blockNode?: boolean;
    /** Add a Checkbox before the treeNodes */
    checkable?: boolean | React.ReactNode;
    /** Controlled checked keys. */
    checkedKeys?: JSONValue;
    /** Check treeNode precisely; parent treeNode and children treeNodes are not associated */
    checkStrictly?: boolean;
    /** Specifies the keys of the default checked treeNodes */
    defaultCheckedKeys?: Key[];
    /** Whether to expand all treeNodes by default */
    defaultExpandAll?: boolean;
    /** Specify the keys of the default expanded treeNodes */
    defaultExpandedKeys?: Key[];
    /** If auto expand parent treeNodes when init */
    defaultExpandParent?: boolean;
    /** Specifies the keys of the default selected treeNodes */
    defaultSelectedKeys?: Key[];
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Specifies whether this Tree or the node is draggable. Use icon: false to disable drag handler icon */
    draggable?: boolean | Record<string, JSONValue>;
    /** Controlled expanded keys. */
    expandedKeys?: Key[];
    /** Customize node title, key, children field name */
    fieldNames?: { title?: string; key?: string; children?: string };
    /** Defines a function to filter (highlight) treeNodes. When the function returns true, the corresponding treeNode will be highlighted */
    filterTreeNode?: FunctionProps;
    /** Config virtual scroll height. Will not support horizontal scroll when enabled */
    height?: number;
    /** Scroll to a visible node by key after rendering. Expand its ancestors first or in the same update. Change requestId to repeat the request. */
    scrollTo?: { key: Key; align?: "top" | "bottom" | "auto"; offset?: number; requestId?: number };
    /** Icon content. */
    icon?: React.ReactNode | FunctionProps;
    /** Controlled loaded keys. */
    loadedKeys?: Key[];
    /** Most recently loaded tree node. Read-only. */
    loadedNode?: JSONValue;
    /** Enable Dash async-load requests, or provide a named browser loader for synchronous Ant Design integration. */
    loadData?: boolean | FunctionProps;
    /** Icon shown while an asynchronously loaded node is pending. */
    switcherLoadingIcon?: React.ReactNode | FunctionProps;
    /** Allows selecting multiple treeNodes */
    multiple?: boolean;
    /** Whether it can be selected */
    selectable?: boolean;
    /** Controlled selected keys. */
    selectedKeys?: Key[];
    /** JSON-safe nodes from the latest selection change. Read-only. */
    selectedNodes?: JSONValue[];
    /** JSON-safe nodes from the latest checked-state change. Read-only. */
    checkedNodes?: JSONValue[];
    /** Half-checked node keys from the latest checked-state change. Read-only. */
    halfCheckedKeys?: Key[];
    /** Latest tree interaction type. Read-only. */
    eventType?: "select" | "check" | "expand" | "load" | "rightClick" | "drop";
    /** Key of the node involved in the latest right-click or drop operation. Read-only. */
    eventKey?: Key;
    /** JSON-safe details from the latest drop operation. Read-only. */
    dropInfo?: JSONValue;
    /** Controls whether to display the icon node (no default style) */
    showIcon?: boolean;
    /** Shows a connecting line */
    showLine?: boolean | { showLeafIcon?: boolean | React.ReactNode | FunctionProps };
    /** Customize expand/collapse icons for tree nodes (Will not rotate automatically in showLine mode) */
    switcherIcon?: React.ReactNode | FunctionProps;
    /** Customize tree node title render */
    titleRender?: FunctionProps;
    /** Tree node definitions. */
    treeData?: JSONValue[];
    /** Disable virtual scroll when set to false */
    virtual?: boolean;
}
