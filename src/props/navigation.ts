import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface PaginationProps extends DashBaseProps, CommonProps {
    /** Current page number. */
    current?: number;
    /** Initial page number. */
    defaultCurrent?: number;
    /** Number of data items per page. */
    pageSize?: number;
    /** Initial number of data items per page. */
    defaultPageSize?: number;
    /** Total number of data items. */
    total?: number;
    /** Whether pagination is disabled. */
    disabled?: boolean;
    /** Hide pagination when there is only one page. */
    hideOnSinglePage?: boolean;
    /** Show fewer page buttons. */
    showLessItems?: boolean;
    /** Show a quick page jumper. */
    showQuickJumper?: boolean | { goButton?: React.ReactNode };
    /** Show the page-size selector. */
    showSizeChanger?: boolean | Record<string, unknown>;
    /** Available page sizes. */
    pageSizeOptions?: Array<string | number>;
    /** Compact pagination mode. */
    simple?: boolean | { readOnly?: boolean };
    /** Pagination size. */
    size?: "small" | "middle" | "large";
    /** Adapt size to screen width. */
    responsive?: boolean;
    /** Show native title tooltips. */
    showTitle?: boolean;
    /** Horizontal alignment. */
    align?: "start" | "center" | "end";
    /** Locale configuration. */
    locale?: Record<string, unknown>;
    /** Semantic DOM class names. */
    classNames?: Record<string, unknown>;
    /** Semantic DOM styles. */
    styles?: Record<string, React.CSSProperties>;
    /** Number of times page or page size changed. */
    n_changes?: number;
    /** Number of times page size changed. */
    n_page_size_changes?: number;
}

export interface StepItem {
    key?: string | number;
    title?: React.ReactNode;
    description?: React.ReactNode;
    content?: React.ReactNode;
    icon?: React.ReactNode;
    subTitle?: React.ReactNode;
    status?: "wait" | "process" | "finish" | "error";
    disabled?: boolean;
    className?: string;
    style?: Record<string, unknown>;
    classNames?: Record<string, string>;
    styles?: Record<string, Record<string, unknown>>;
}

export interface StepsProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Whether users can click a step to change current. Defaults to false. */
    clickable?: boolean;
    /** Step item definitions. */
    items?: StepItem[];
    /** Current step index. */
    current?: number;
    /** Initial step index. */
    initial?: number;
    /** Current step status. */
    status?: "wait" | "process" | "finish" | "error";
    /** Progress percentage. */
    percent?: number;
    /** Steps display type. */
    type?: "default" | "navigation" | "inline" | "panel" | "dot";
    /** Visual variant for applicable step types. */
    variant?: "filled" | "outlined";
    /** Step size. */
    size?: "small" | "default" | "medium";
    /** Steps orientation. */
    orientation?: "horizontal" | "vertical";
    /** Legacy alias for orientation; use orientation for new code. */
    direction?: "horizontal" | "vertical";
    /** Position of titles relative to step icons. */
    titlePlacement?: "horizontal" | "vertical";
    /** Legacy alias for titlePlacement; use titlePlacement for new code. */
    labelPlacement?: "horizontal" | "vertical";
    /** Whether to render progress dots. */
    progressDot?: boolean;
    /** Whether to switch orientation responsively. */
    responsive?: boolean;
    /** Whether to collapse overflowing step labels. */
    ellipsis?: boolean;
    /** Maximum number of visible step items. */
    maxCount?: number;
    /** Visible item offset in inline mode. */
    offset?: number;
    /** Semantic DOM class names. */
    classNames?: Record<string, unknown>;
    /** Semantic DOM styles. */
    styles?: Record<string, Record<string, unknown>>;
    /** Number of times the current step changed. */
    n_changes?: number;
}

export interface TabItem {
    key: string;
    label: React.ReactNode;
    children?: React.ReactNode;
    icon?: React.ReactNode;
    closeIcon?: React.ReactNode;
    disabled?: boolean;
    forceRender?: boolean;
    destroyOnHidden?: boolean;
    closable?: boolean;
    className?: string;
    style?: React.CSSProperties;
}

export interface TabBarExtraContent {
    /** Content displayed before the tab list. */
    left?: React.ReactNode;
    /** Content displayed after the tab list. */
    right?: React.ReactNode;
}

export interface TabsProps extends DashBaseProps, CommonProps {
    /** The children of the component. */
    children?: React.ReactNode;
    /** Tab item definitions. */
    items?: TabItem[];
    /** Currently active tab key. */
    activeKey?: string;
    /** Initially active tab key. */
    defaultActiveKey?: string;
    /** Tabs visual type. */
    type?: "line" | "card" | "editable-card";
    /** Tabs size. */
    size?: "small" | "middle" | "large";
    /** Whether the tab bar is centered. */
    centered?: boolean;
    /** Logical tab bar placement. */
    tabPlacement?: "top" | "end" | "bottom" | "start";
    /** Legacy alias for tabPlacement; use tabPlacement for new code. */
    tabPosition?: "top" | "right" | "bottom" | "left";
    /** Whether tab ink bar and panes are animated. */
    animated?: boolean | { inkBar?: boolean; tabPane?: boolean };
    /** Destroy hidden tab panes. */
    destroyOnHidden?: boolean;
    /** Extra content displayed in the tab bar. */
    tabBarExtraContent?: TabBarExtraContent;
    /** Gap between tab headers. */
    tabBarGutter?: number;
    /** Inline style for the tab bar. */
    tabBarStyle?: React.CSSProperties;
    /** Icon for adding an editable tab. */
    addIcon?: React.ReactNode;
    /** Icon for removing an editable tab. */
    removeIcon?: React.ReactNode;
    /** Icon for the overflow menu. */
    moreIcon?: React.ReactNode;
    /** Overflow menu configuration. */
    more?: Record<string, unknown>;
    /** Whether to hide the editable-card add button. */
    hideAdd?: boolean;
    /** Ink bar alignment configuration. */
    indicator?: { align?: "start" | "center" | "end" };
    /** Semantic DOM class names. */
    classNames?: Record<string, unknown>;
    /** Semantic DOM styles. */
    styles?: Record<string, React.CSSProperties | Record<string, React.CSSProperties>>;
    /** Number of times the active tab changed. */
    n_changes?: number;
    /** Last clicked tab key. */
    clickedKey?: string;
    /** Number of times a tab was clicked. */
    n_clicks?: number;
    /** Last editable-card action. */
    editAction?: "add" | "remove";
    /** Key removed by an editable-card action. */
    editedKey?: string;
    /** Number of editable-card actions. */
    n_edits?: number;
}
