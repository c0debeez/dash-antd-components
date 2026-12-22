import React from "react";
import { DashNode, DisabledProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { AntdComponentProps, JSONValue } from "props/shared/antd";

export interface TransferProps extends AntdComponentProps, DisabledProps, PersistenceProps, SemanticDOMProps {
    /** Transfer data source. */
    dataSource?: Array<Record<string, JSONValue>>;
    /** Target keys of the transfer list. */
    targetKeys?: Array<string | number>;
    /** Selected keys in both transfer lists. */
    selectedKeys?: Array<string | number>;
    /** Transfer titles. */
    titles?: React.ReactNode[];
    /** Transfer operation button content. */
    actions?: React.ReactNode[];
    /** Whether search is enabled. */
    showSearch?: boolean | { placeholder?: string; defaultValue?: string };
    /** Direction of the most recent move. */
    direction?: "left" | "right";
    /** Keys moved by the most recent operation. */
    moveKeys?: Array<string | number>;
    /** Whether both transfer lists are disabled. */
    disabled?: boolean;
    /** Named function reference used to filter transfer items. */
    filterOption?: FunctionProps;
    /** Fixed footer content or a named render function reference. */
    footer?: DashNode | FunctionProps;
    /** Transfer component locale text. */
    locale?: Record<string, JSONValue>;
    /** Whether items can only be moved to the target list. */
    oneWay?: boolean;
    /** Pagination configuration for transfer lists. */
    pagination?: boolean | Record<string, JSONValue>;
    /** Named function reference used to render transfer items. */
    render?: FunctionProps;
    /** Named function that renders a list using Ant Design's list render props. Return undefined for the default list. */
    listRender?: FunctionProps;
    /** Labels for select-all controls. */
    selectAllLabels?: Array<React.ReactNode | FunctionProps>;
    /** Named function used to derive item keys. */
    rowKey?: FunctionProps;
    /** Custom selections icon. */
    selectionsIcon?: React.ReactNode;
    /** Whether select-all controls are visible. */
    showSelectAll?: boolean;
    /** Validation status. */
    status?: "error" | "warning";
    /** Selected keys in the source list. */
    sourceSelectedKeys?: Array<string | number>;
    /** Selected keys in the target list. */
    targetSelectedKeys?: Array<string | number>;
    /** List associated with the most recent search. */
    searchDirection?: "left" | "right";
    /** Current transfer search text. */
    searchValue?: string;
    /** List associated with the most recent scroll. */
    scrollDirection?: "left" | "right";
    /** Latest list scroll coordinates. */
    scrollPosition?: { scrollLeft: number; scrollTop: number };
}
