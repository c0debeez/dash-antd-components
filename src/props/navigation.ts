import React from "react";
import { CommonProps } from "props/common";
import { FunctionProps } from "props/compound";
import { DashBaseProps, DashStyle, PersistenceProps } from "props/dash";

export type PaginationSemanticDOM = "root" | "item";

export interface PaginationProps extends DashBaseProps, CommonProps, PersistenceProps {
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
    /** Threshold above which the page-size selector is shown by default. */
    totalBoundaryShowSizeChanger?: number;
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
    pageSizeOptions?: number[];
    /** Named function reference used to customize pagination items. */
    itemRender?: FunctionProps;
    /** Named function reference used to display the total and current range. */
    showTotal?: FunctionProps;
    /** Compact pagination mode. */
    simple?: boolean | { readOnly?: boolean };
    /** Pagination size. */
    size?: "small" | "medium" | "large";
    /** Adapt size to screen width. */
    responsive?: boolean;
    /** Show native title tooltips. */
    showTitle?: boolean;
    /** Horizontal alignment. */
    align?: "start" | "center" | "end";
    /** Semantic DOM class names or a named function reference. */
    classNames?: Partial<Record<PaginationSemanticDOM, string>> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Partial<Record<PaginationSemanticDOM, DashStyle>> | FunctionProps;
    /** Number of times page or page size changed. */
    n_changes?: number;
    /** Number of times page size changed. */
    n_page_size_changes?: number;
}

export interface StepItem {
    key?: string | number;
    title?: React.ReactNode;
    /** @deprecated Use content instead. */
    description?: React.ReactNode;
    content?: React.ReactNode;
    icon?: React.ReactNode;
    subTitle?: React.ReactNode;
    status?: "wait" | "process" | "finish" | "error";
    disabled?: boolean;
    className?: string;
    style?: DashStyle;
    classNames?: Partial<Record<StepItemSemanticDOM, string>>;
    styles?: Partial<Record<StepItemSemanticDOM, DashStyle>>;
}

export type StepsSemanticDOM =
    | "root"
    | "item"
    | "itemWrapper"
    | "itemIcon"
    | "itemSection"
    | "itemHeader"
    | "itemTitle"
    | "itemSubtitle"
    | "itemContent"
    | "itemRail";

export type StepItemSemanticDOM =
    "root" | "wrapper" | "icon" | "section" | "header" | "title" | "subtitle" | "content" | "rail";

export interface StepsProps extends DashBaseProps, CommonProps, PersistenceProps {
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
    size?: "small" | "medium";
    /** Steps orientation. */
    orientation?: "horizontal" | "vertical";
    /** Legacy steps orientation. @deprecated Use orientation instead. */
    direction?: "horizontal" | "vertical";
    /** Position of titles relative to step icons. */
    titlePlacement?: "horizontal" | "vertical";
    /** Legacy title position relative to step icons. @deprecated Use titlePlacement instead. */
    labelPlacement?: "horizontal" | "vertical";
    /** Legacy dot display configuration; accepts a named function reference for custom dots. @deprecated Use type="dot" instead. */
    progressDot?: boolean | FunctionProps;
    /** Named function reference used to customize step icons. */
    iconRender?: FunctionProps;
    /** Whether to switch orientation responsively. */
    responsive?: boolean;
    /** Whether to collapse overflowing step labels. */
    ellipsis?: boolean;
    /** Maximum number of visible step items. */
    maxCount?: number;
    /** Visible item offset in inline mode. */
    offset?: number;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Partial<Record<StepsSemanticDOM, string>> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Partial<Record<StepsSemanticDOM, DashStyle>> | FunctionProps;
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
    style?: DashStyle;
}

export interface TabsMoreProps {
    /** Custom overflow menu icon. */
    icon?: React.ReactNode;
    /** Overflow menu trigger action. */
    trigger?: "hover" | "click";
}

export interface TabBarExtraContent {
    /** Content displayed before the tab list. */
    left?: React.ReactNode;
    /** Content displayed after the tab list. */
    right?: React.ReactNode;
}

export interface TabsIndicator {
    /** Indicator width or a named function reference derived from the original width. */
    size?: number | FunctionProps;
    /** Indicator alignment. */
    align?: "start" | "center" | "end";
}

export interface TabsSemanticClassNames {
    root?: string;
    header?: string;
    item?: string;
    remove?: string;
    indicator?: string;
    body?: string;
    content?: string;
    popup?: { root?: string };
}

export interface TabsSemanticStyles {
    root?: DashStyle;
    header?: DashStyle;
    item?: DashStyle;
    remove?: DashStyle;
    indicator?: DashStyle;
    body?: DashStyle;
    content?: DashStyle;
    popup?: { root?: DashStyle };
}

export interface TabsProps extends DashBaseProps, CommonProps, PersistenceProps {
    /** Legacy compound TabPane children. Prefer items for new code. */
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
    size?: "small" | "medium" | "large";
    /** Whether the tab bar is centered. */
    centered?: boolean;
    /** Logical tab bar placement. */
    tabPlacement?: "top" | "end" | "bottom" | "start";
    /** Legacy physical tab position. @deprecated Use tabPlacement instead. */
    tabPosition?: "top" | "right" | "bottom" | "left";
    /** Whether tab ink bar and panes are animated. */
    animated?: boolean | { inkBar?: boolean; tabPane?: boolean };
    /** Destroy hidden tab panes. */
    destroyOnHidden?: boolean;
    /** Legacy hidden-pane cleanup option. @deprecated Use destroyOnHidden instead. */
    destroyInactiveTabPane?: boolean;
    /** Extra content displayed in the tab bar. */
    tabBarExtraContent?:
        | string
        | number
        | boolean
        | {
              left?: React.ReactNode;
              right?: React.ReactNode;
          };
    /** Gap between tab headers. */
    tabBarGutter?: number;
    /** Inline style for the tab bar. */
    tabBarStyle?: DashStyle;
    /** Icon for adding an editable tab. */
    addIcon?: React.ReactNode;
    /** Icon for removing an editable tab. */
    removeIcon?: React.ReactNode;
    /** Legacy direct overflow icon. Prefer more.icon for new code. */
    moreIcon?: React.ReactNode;
    /** Overflow menu configuration. */
    more?: TabsMoreProps;
    /** Whether to hide the editable-card add button. */
    hideAdd?: boolean;
    /** Ink bar alignment configuration. */
    indicator?: TabsIndicator;
    /** Named function reference used to customize the tab bar and return a ReactNode. */
    renderTabBar?: FunctionProps;
    /** Legacy overflow popup class name. @deprecated Use classNames.popup.root instead. */
    popupClassName?: string;
    /** Semantic DOM class names or a named function reference. */
    classNames?: TabsSemanticClassNames | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: TabsSemanticStyles | FunctionProps;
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
    /** Last tab-bar scroll direction. */
    scrollDirection?: "left" | "right" | "top" | "bottom";
    /** Number of tab-bar scroll events. */
    n_scrolls?: number;
}
