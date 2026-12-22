import React from "react";
import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CardProps extends DataDisplayBaseProps, ChildrenProps, PersistenceProps, SemanticDOMProps {
    /** Card action nodes. A Python list of Dash components is accepted. */
    actions?: React.ReactNode[];
    /** Current TabPane's key */
    activeTabKey?: string;
    /** Card cover */
    cover?: React.ReactNode;
    /** Initial active TabPane's key, if activeTabKey is not set */
    defaultActiveTabKey?: string;
    /** Content to render in the top-right corner of the card */
    extra?: React.ReactNode;
    /** Lift up when hovering card */
    hoverable?: boolean;
    /** Whether to show a loading state. */
    loading?: boolean;
    /** Component size. */
    size?: "small" | "medium";
    /** Extra content in tab bar */
    tabBarExtraContent?: React.ReactNode;
    /** List of TabPane's head */
    tabList?: Array<Record<string, JSONValue>>;
    /** Tabs */
    tabProps?: Record<string, JSONValue>;
    /** Title content. */
    title?: React.ReactNode;
    /** Card type. Ant Design currently accepts "inner". */
    type?: string;
    /** Variants of Card */
    variant?: "outlined" | "borderless";
}
