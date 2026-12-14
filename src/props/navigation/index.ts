import React from "react";
import { CommonProps } from "props/shared/common";
import { FunctionProps } from "props/shared/compound";
import { DashBaseProps, DashStyle, PersistenceProps } from "props/shared/dash";
import type { DropdownMenuItem } from "./Dropdown";

export * from "./Anchor";
export * from "./Breadcrumb";
export * from "./Dropdown";
export * from "./Menu";

export type PaginationSemanticDOM = "root" | "item";

export interface PaginationComponents {
    /** Named JavaScript component factory used to render the page-size selector. */
    sizeChanger?: FunctionProps;
}

export interface PaginationProps extends DashBaseProps, CommonProps, PersistenceProps {
    /** Recommended page preserving the current data position after a page-size change. Read-only. */
    recommendPage?: number;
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
    pageSizeOptions?: Array<number | string>;
    /** Component overrides supported by Ant Design. */
    components?: PaginationComponents;
    /** ARIA role applied to the pagination root. */
    role?: string;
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
    classNames?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface StepItem {
    key?: string | number;
    title?: React.ReactNode;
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
    /** Position of titles relative to step icons. */
    titlePlacement?: "horizontal" | "vertical";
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
    classNames?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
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
    /** Controlled overflow menu visibility. Changes are published back to more.open. */
    open?: boolean;
    /** Custom overflow menu icon. */
    icon?: React.ReactNode;
    /** Overflow menu trigger action. */
    trigger?: "hover" | "click";
    /** Named function reference used to customize the overflow popup. */
    popupRender?: FunctionProps;
}

export interface TabsContextMenu {
    /** Menu entries shown when a tab header is right-clicked. */
    items: DropdownMenuItem[];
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
    /** Whether tab ink bar and panes are animated. */
    animated?: boolean | { inkBar?: boolean; tabPane?: boolean };
    /** Destroy hidden tab panes. */
    destroyOnHidden?: boolean;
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
    /** Custom overflow menu icon. Prefer more.icon. */
    moreIcon?: React.ReactNode;
    /** Overflow menu configuration. */
    more?: TabsMoreProps;
    /** Whether to hide the editable-card add button. */
    hideAdd?: boolean;
    /** Ink bar alignment configuration. */
    indicator?: TabsIndicator;
    /** Named function reference used to customize the tab bar and return a ReactNode. */
    renderTabBar?: FunctionProps;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, any> | FunctionProps; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Last clicked tab key. */
    clickedKey?: string;
    /** Number of times a tab was clicked. */
    n_clicks?: number;
    /** Number of editable-card actions. Use as a callback input to observe repeated identical actions. Read-only. */
    n_edit?: number;
    /** Last editable-card action. Read with n_edit to handle repeated actions. */
    editAction?: "add" | "remove";
    /** Key removed by an editable-card action. */
    editedKey?: string;
    /** Let a middle click on a removable editable-card tab request removal. */
    middleClickClose?: boolean;
    /** Right-click menu for enabled tab headers. An empty list disables the menu. */
    contextMenu?: TabsContextMenu;
    /** Tab key associated with the last context menu action. Read-only. */
    contextTabKey?: string;
    /** Menu item key associated with the last context menu action. Read-only. */
    contextMenuKey?: string;
    /** Number of context menu actions, including repeated selections. Read-only. */
    n_context_menu_clicks?: number;
    /** Last tab-bar scroll direction. */
    scrollDirection?: "left" | "right" | "top" | "bottom";
}
