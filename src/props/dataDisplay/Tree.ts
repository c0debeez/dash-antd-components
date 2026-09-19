import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface TreeProps extends Omit<DataDisplayBaseProps, "children">, PersistenceProps, SemanticDOMProps {
    /** Ant Design allowDrop configuration. */
    allowDrop?: FunctionProps;
    /** Ant Design autoExpandParent configuration. */
    autoExpandParent?: boolean;
    /** Ant Design blockNode configuration. */
    blockNode?: boolean;
    /** Ant Design checkable configuration. */
    checkable?: boolean | React.ReactNode;
    /** Controlled checked keys. */
    checkedKeys?: JSONValue;
    /** Ant Design checkStrictly configuration. */
    checkStrictly?: boolean;
    /** Ant Design defaultCheckedKeys configuration. */
    defaultCheckedKeys?: Key[];
    /** Ant Design defaultExpandAll configuration. */
    defaultExpandAll?: boolean;
    /** Ant Design defaultExpandedKeys configuration. */
    defaultExpandedKeys?: Key[];
    /** Ant Design defaultExpandParent configuration. */
    defaultExpandParent?: boolean;
    /** Ant Design defaultSelectedKeys configuration. */
    defaultSelectedKeys?: Key[];
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design draggable configuration. */
    draggable?: boolean | Record<string, JSONValue>;
    /** Controlled expanded keys. */
    expandedKeys?: Key[];
    /** Ant Design fieldNames configuration. */
    fieldNames?: { title?: string; key?: string; children?: string };
    /** Ant Design filterTreeNode configuration. */
    filterTreeNode?: FunctionProps;
    /** Ant Design height configuration. */
    height?: number;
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
    /** Ant Design multiple configuration. */
    multiple?: boolean;
    /** Ant Design selectable configuration. */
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
    /** Ant Design showIcon configuration. */
    showIcon?: boolean;
    /** Ant Design showLine configuration. */
    showLine?: boolean | { showLeafIcon?: boolean | React.ReactNode | FunctionProps };
    /** Ant Design switcherIcon configuration. */
    switcherIcon?: React.ReactNode | FunctionProps;
    /** Ant Design titleRender configuration. */
    titleRender?: FunctionProps;
    /** Tree node definitions. */
    treeData?: JSONValue[];
    /** Ant Design virtual configuration. */
    virtual?: boolean;
}
