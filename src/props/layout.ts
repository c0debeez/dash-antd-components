import { CommonProps } from "props/common";
import { DashBaseProps, DashStyle, PersistenceProps } from "props/dash";
import React from "react";
import type {
    DividerProps as AntdDividerProps,
    FlexProps as AntdFlexProps,
    LayoutProps as AntdLayoutProps,
    SiderProps as AntdSiderProps,
    SpaceProps as AntdSpaceProps,
    SplitterProps as AntdSplitterProps,
    MasonryProps as AntdMasonryProps,
} from "antd";
import type { SpaceCompactProps as AntdSpaceCompactProps } from "antd/es/space/Compact";
import type { PanelProps as AntdPanelProps } from "antd/es/splitter/interface";
import type { FunctionReference } from "props/button";

export type DividerTitlePlacement = "start" | "end" | "center";
export type DividerSize = "small" | "medium" | "large";
export type DividerSemanticDOM = "root" | "rail" | "content";
export type DividerClassNames = Partial<Record<DividerSemanticDOM, string>> | FunctionReference;
export type DividerStyles = Partial<Record<DividerSemanticDOM, React.CSSProperties>> | FunctionReference;

export interface DividerProps extends DashBaseProps, CommonProps {
    /** The wrapped title. */
    children?: React.ReactNode;
    /** Horizontal or vertical direction. Deprecated by Ant Design; use orientation instead. Default: horizontal */
    type?: AntdDividerProps["type"];
    /** Horizontal or vertical orientation. Default: horizontal */
    orientation?: AntdDividerProps["orientation"];
    /** Whether the divider is vertical. orientation takes precedence when both are set. Default: false */
    vertical?: AntdDividerProps["vertical"];
    /** The placement of the title inside the divider. Default: center */
    titlePlacement?: DividerTitlePlacement;
    /** Margin between the title and its nearest rail when titlePlacement is not center. Deprecated by Ant Design; use styles.content.margin instead. */
    orientationMargin?: AntdDividerProps["orientationMargin"];
    /** Whether the line is dashed. Default: false */
    dashed?: AntdDividerProps["dashed"];
    /** Whether the line is dashed, dotted or solid. Default: solid */
    variant?: AntdDividerProps["variant"];
    /** Spacing size, only valid for horizontal dividers. */
    size?: DividerSize;
    /** Whether divider text uses the plain body-text style. Default: false */
    plain?: AntdDividerProps["plain"];
    /** Customize root, rail and content semantic classes with an object or named function reference. */
    classNames?: DividerClassNames;
    /** Customize root, rail and content semantic inline styles with an object or named function reference. */
    styles?: DividerStyles;
}

export interface FlexProps extends DashBaseProps, CommonProps {
    /** Flex items rendered inside the container. */
    children?: React.ReactNode;
    /** Whether the main axis is vertical. Default: false */
    vertical?: AntdFlexProps["vertical"];
    /** Main-axis orientation. Default: horizontal */
    orientation?: AntdFlexProps["orientation"];
    /** Whether items stay on one line or wrap onto multiple lines. Default: nowrap */
    wrap?: AntdFlexProps["wrap"];
    /** Alignment along the main axis. Default: normal */
    justify?: React.CSSProperties["justifyContent"];
    /** Alignment along the cross axis. Default: normal */
    align?: React.CSSProperties["alignItems"];
    /** CSS flex shorthand applied to the container. Default: normal */
    flex?: React.CSSProperties["flex"];
    /** Gap between items, using a preset size or any CSS gap value. */
    gap?: number | string;
    /** HTML element type used for the root node. Default: div */
    component?: string;
}

export type RowAlign = "top" | "middle" | "bottom" | "stretch";
export type RowJustify = "start" | "end" | "center" | "space-around" | "space-between" | "space-evenly";

export interface ColProps extends DashBaseProps, CommonProps {
    /** Content rendered inside the grid column. */
    children?: React.ReactNode;
    /** Flex layout style. */
    flex?: number | string;
    /** Number of grid cells to occupy; 0 hides the column. */
    span?: number;
    /** Grid order. Default: 0 */
    order?: number;
    /** Number of cells to offset from the left. Default: 0 */
    offset?: number;
    /** Number of cells to move to the right. Default: 0 */
    push?: number;
    /** Number of cells to move to the left. Default: 0 */
    pull?: number;
    /** Responsive configuration for screens narrower than 576px. */
    xs?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 576px wide. */
    sm?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 768px wide. */
    md?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 992px wide. */
    lg?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 1200px wide. */
    xl?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 1600px wide. */
    xxl?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
    /** Responsive configuration for screens at least 1920px wide. */
    xxxl?:
        | number
        | {
              flex?: number | string;
              span?: number;
              order?: number;
              offset?: number;
              push?: number;
              pull?: number;
          };
}

export interface RowProps extends DashBaseProps, CommonProps {
    /** Grid columns rendered inside the row. */
    children?: React.ReactNode;
    /** Grid spacing as a value, responsive object, or [horizontal, vertical] pair. Default: 0 */
    gutter?:
        | number
        | string
        | {
              xs?: number;
              sm?: number;
              md?: number;
              lg?: number;
              xl?: number;
              xxl?: number;
              xxxl?: number;
          }
        | (
              | number
              | string
              | {
                    xs?: number;
                    sm?: number;
                    md?: number;
                    lg?: number;
                    xl?: number;
                    xxl?: number;
                    xxxl?: number;
                }
          )[];
    /** Vertical alignment, optionally configured per breakpoint. Default: top */
    align?:
        | RowAlign
        | {
              xs?: RowAlign;
              sm?: RowAlign;
              md?: RowAlign;
              lg?: RowAlign;
              xl?: RowAlign;
              xxl?: RowAlign;
              xxxl?: RowAlign;
          };
    /** Horizontal arrangement, optionally configured per breakpoint. Default: start */
    justify?:
        | RowJustify
        | {
              xs?: RowJustify;
              sm?: RowJustify;
              md?: RowJustify;
              lg?: RowJustify;
              xl?: RowJustify;
              xxl?: RowJustify;
              xxxl?: RowJustify;
          };
    /** Whether columns automatically wrap onto another row. Default: true */
    wrap?: boolean;
}

export interface LayoutProps extends DashBaseProps, CommonProps {
    /** Content rendered inside the layout container. */
    children?: React.ReactNode;
    /** Whether the layout contains a Sider. Usually inferred automatically; useful for avoiding SSR style flicker. */
    hasSider?: AntdLayoutProps["hasSider"];
}

export interface LayoutSectionProps extends DashBaseProps, CommonProps {
    /** Content rendered inside the layout section. */
    children?: React.ReactNode;
}

export type SiderSemanticDOM = "root" | "body";
export type SiderClassNames = Partial<Record<SiderSemanticDOM, string>> | FunctionReference;
export type SiderStyles = Partial<Record<SiderSemanticDOM, DashStyle>> | FunctionReference;

export interface SiderProps extends DashBaseProps, CommonProps, PersistenceProps {
    /** Content rendered inside the sidebar. */
    children?: React.ReactNode;
    /** Whether the sidebar can be collapsed. Default: false */
    collapsible?: AntdSiderProps["collapsible"];
    /** Current collapsed state. */
    collapsed?: AntdSiderProps["collapsed"];
    /** Initial collapsed state. Default: false */
    defaultCollapsed?: AntdSiderProps["defaultCollapsed"];
    /** Reverse the trigger arrow direction when the sidebar is on the right. Default: false */
    reverseArrow?: AntdSiderProps["reverseArrow"];
    /** Styles for the special trigger displayed when collapsedWidth is 0. */
    zeroWidthTriggerStyle?: DashStyle;
    /** Custom collapse trigger; set to null to hide the trigger. */
    trigger?: React.ReactNode;
    /** Width of the sidebar. Default: 200 */
    width?: AntdSiderProps["width"];
    /** Width of the collapsed sidebar; 0 displays a special trigger. Default: 80 */
    collapsedWidth?: AntdSiderProps["collapsedWidth"];
    /** Responsive collapse breakpoint. */
    breakpoint?: AntdSiderProps["breakpoint"];
    /** Color theme of the sidebar. Default: dark */
    theme?: AntdSiderProps["theme"];
    /** Whether the responsive breakpoint is currently broken. */
    breakpointBroken?: boolean;
    /** Collapse trigger type emitted by Ant Design. */
    collapseType?: "clickTrigger" | "responsive";
    /** An integer that represents the number of times this sider collapsed state changed. */
    n_collapses?: number;
    /** An integer that represents the number of times this sider breakpoint state changed. */
    n_breakpoints?: number;
    /** Classes for the root and body semantic elements, supplied as an object or named function reference. */
    classNames?: SiderClassNames;
    /** Inline styles for the root and body semantic elements, supplied as an object or named function reference. */
    styles?: SiderStyles;
}

export interface SpaceProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The space size */
    size?: number | "small" | "middle" | "medium" | "large" | (number | "small" | "middle" | "medium" | "large")[];
    /** Set vertical layout */
    vertical?: AntdSpaceProps["vertical"];
    /** Space direction. Deprecated by Ant Design; use orientation instead. */
    direction?: AntdSpaceProps["direction"];
    /** Set orientation of layout */
    orientation?: AntdSpaceProps["orientation"];
    /** align items */
    align?: AntdSpaceProps["align"];
    /** Set split element */
    split?: React.ReactNode;
    /** Set separator element */
    separator?: React.ReactNode;
    /** Auto wrap line, when horizontal effective */
    wrap?: AntdSpaceProps["wrap"];
    /** Semantic DOM classes supplied as an object or named function reference. */
    classNames?: Partial<Record<"root" | "item" | "separator", string>> | FunctionReference;
    /** Semantic DOM styles supplied as an object or named function reference. */
    styles?: Partial<Record<"root" | "item" | "separator", React.CSSProperties>> | FunctionReference;
}

export interface SpaceCompactProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Compact block mode */
    block?: AntdSpaceCompactProps["block"];
    /** Compact direction. Deprecated by Ant Design; use orientation instead. */
    direction?: AntdSpaceCompactProps["direction"];
    /** Set orientation of layout */
    orientation?: AntdSpaceCompactProps["orientation"];
    /** Set vertical layout */
    vertical?: AntdSpaceCompactProps["vertical"];
    /** Child component size */
    size?: AntdSpaceCompactProps["size"];
}

export interface SplitterProps extends DashBaseProps, CommonProps {
    /** Panel children only. */
    children?: React.ReactNode;
    /** Layout orientation. Deprecated by Ant Design; use orientation instead. Default: horizontal */
    layout?: AntdSplitterProps["layout"];
    /** Layout orientation. Default: horizontal */
    orientation?: AntdSplitterProps["orientation"];
    /** Whether the layout is vertical. orientation takes precedence. Default: false */
    vertical?: AntdSplitterProps["vertical"];
    /** Custom dragger icon. */
    draggerIcon?: React.ReactNode;
    /** Global collapse motion and icon configuration. */
    collapsible?: AntdSplitterProps["collapsible"];
    /** Custom collapsible icon. Deprecated by Ant Design; use collapsible.icon instead. */
    collapsibleIcon?: AntdSplitterProps["collapsibleIcon"];
    /** Whether to destroy all hidden panel content when its size is 0. Individual Panel values override this. Default: false */
    destroyOnHidden?: AntdSplitterProps["destroyOnHidden"];
    /** Whether to defer panel rendering while dragging. Default: false */
    lazy?: AntdSplitterProps["lazy"];
    /** Controlled panel sizes. Updated with pixel sizes after resizing. */
    sizes?: Array<number | string>;
    /** Current panel collapsed states emitted by collapse events */
    collapsed?: boolean[];
    /** Dragger double-clicked panel index */
    draggerDoubleClickIndex?: number;
    /** An integer that represents the number of times panels resized */
    n_resizes?: number;
    /** An integer that represents the number of times panel collapse changed */
    n_collapses?: number;
    /** An integer that represents the number of times dragger was double clicked */
    n_dragger_double_clicks?: number;
    /** Semantic DOM classes supplied as an object or named function reference. */
    classNames?: Record<string, unknown> | FunctionReference;
    /** Semantic DOM styles supplied as an object or named function reference. */
    styles?: Record<string, unknown> | FunctionReference;
}

export interface PanelProps extends DashBaseProps, CommonProps {
    /** Panel content. */
    children?: React.ReactNode;
    /** Minimum panel size in pixels or as a percentage string. */
    min?: AntdPanelProps["min"];
    /** Maximum panel size in pixels or as a percentage string. */
    max?: AntdPanelProps["max"];
    /** Controlled panel size in pixels or as a percentage string. */
    size?: AntdPanelProps["size"];
    /** Whether the panel is collapsible and its start, end, and icon visibility configuration. Default: false */
    collapsible?: AntdPanelProps["collapsible"];
    /** Whether the panel can be resized by dragging. Default: true */
    resizable?: AntdPanelProps["resizable"];
    /** Initial panel size in pixels or as a percentage string. */
    defaultSize?: AntdPanelProps["defaultSize"];
    /** Whether to destroy this panel's content when its size is 0. Overrides Splitter.destroyOnHidden. */
    destroyOnHidden?: AntdPanelProps["destroyOnHidden"];
}

export interface MasonryProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Masonry item definitions. */
    items?: MasonryItemProps[];
    /** Named function used to render each masonry item. */
    itemRender?: FunctionReference;
    /** Number of columns in the masonry grid layout */
    columns?:
        | number
        | {
              xs?: number;
              sm?: number;
              md?: number;
              lg?: number;
              xl?: number;
              xxl?: number;
              xxxl?: number;
          };
    /** Spacing between items */
    gutter?:
        | number
        | string
        | {
              xs?: number;
              sm?: number;
              md?: number;
              lg?: number;
              xl?: number;
              xxl?: number;
              xxxl?: number;
          }
        | (
              | number
              | string
              | {
                    xs?: number;
                    sm?: number;
                    md?: number;
                    lg?: number;
                    xl?: number;
                    xxl?: number;
                    xxxl?: number;
                }
          )[];
    /** Whether to recalculate layout when item content resizes */
    fresh?: AntdMasonryProps["fresh"];
    /** Semantic DOM classes supplied as an object or named function reference. */
    classNames?: Partial<Record<"root" | "item", string>> | FunctionReference;
    /** Semantic DOM styles supplied as an object or named function reference. */
    styles?: Partial<Record<"root" | "item", React.CSSProperties>> | FunctionReference;
    /** Layout order emitted by Ant Design when item column placement changes */
    layout?: Array<Record<string, unknown>>;
    /** An integer that represents the number of times masonry layout changed */
    n_layout_changes?: number;
}

export interface MasonryItemProps extends DashBaseProps {
    /** Custom display content. Takes precedence over itemRender. */
    children?: React.ReactNode;
    /** Column to which the item is assigned. */
    column?: number;
    /** Custom JSON-serializable data passed to itemRender. */
    data: string | number | boolean | Record<string, unknown> | unknown[];
    /** Cached item height. */
    height?: number;
}
