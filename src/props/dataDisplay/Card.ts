import React from "react";
import { SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CardProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Card action nodes. A Python list of Dash components is accepted. */
    actions?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Ant Design activeTabKey configuration. */
    activeTabKey?: string;
    /** Ant Design cover configuration. */
    cover?: React.ReactNode;
    /** Ant Design defaultActiveTabKey configuration. */
    defaultActiveTabKey?: string;
    /** Ant Design extra configuration. */
    extra?: React.ReactNode;
    /** Ant Design hoverable configuration. */
    hoverable?: boolean;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Ant Design tabBarExtraContent configuration. */
    tabBarExtraContent?: React.ReactNode;
    /** Ant Design tabList configuration. */
    tabList?: Array<Record<string, JSONValue>>;
    /** Ant Design tabProps configuration. */
    tabProps?: Record<string, JSONValue>;
    /** Title content. */
    title?: React.ReactNode;
    /** Card type. Ant Design currently accepts "inner". */
    type?: string;
    /** Ant Design variant configuration. */
    variant?: "outlined" | "borderless";
}
