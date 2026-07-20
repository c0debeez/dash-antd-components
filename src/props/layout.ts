import { CommonProps } from "props/common";
import { DashBaseProps, PersistenceProps } from "props/dash";
import React from "react";
import type {
    DividerProps as AntdDividerProps,
    FlexProps as AntdFlexProps,
    ColProps as AntdColProps,
    RowProps as AntdRowProps,
    LayoutProps as AntdLayoutProps,
    SiderProps as AntdSiderProps,
    SpaceProps as AntdSpaceProps,
    SplitterProps as AntdSplitterProps,
    MasonryProps as AntdMasonryProps,
} from "antd";
import type { SpaceCompactProps as AntdSpaceCompactProps } from "antd/es/space/Compact";
import type { PanelProps as AntdPanelProps } from "antd/es/splitter/interface";

export interface DividerProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Divider orientation. Deprecated by Ant Design; use orientation instead. */
    type?: AntdDividerProps["type"];
    /** The position of title inside divider */
    orientation?: AntdDividerProps["orientation"];
    /** Whether the divider is vertical */
    vertical?: AntdDividerProps["vertical"];
    /** The placement of the title inside the divider */
    titlePlacement?: AntdDividerProps["titlePlacement"];
    /** Margin for divider title orientation. Deprecated by Ant Design; use styles.content.margin instead. */
    orientationMargin?: AntdDividerProps["orientationMargin"];
    /** Whether line is dashed */
    dashed?: AntdDividerProps["dashed"];
    /** Whether line is dashed, dotted or solid, default is solid */
    variant?: AntdDividerProps["variant"];
    /**  Set the size of the divider */
    size?: AntdDividerProps["size"];
    /** Divider text show as plain style */
    plain?: AntdDividerProps["plain"];
    /** Semantic DOM class. */
    classNames?: AntdDividerProps["classNames"];
    /** Semantic DOM style. */
    styles?: AntdDividerProps["styles"];
}

export interface FlexProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Is direction of the flex vertical, use flex-direction: column */
    vertical?: AntdFlexProps["vertical"];
    /**  Set orientation of layout */
    orientation?: AntdFlexProps["orientation"];
    /** Set whether the element is displayed in a single line or in multiple lines */
    wrap?: AntdFlexProps["wrap"];
    /** Sets the alignment of elements in the direction of the main axis */
    justify?: React.CSSProperties["justifyContent"];
    /** Sets the alignment of elements in the direction of the cross axis */
    align?: React.CSSProperties["alignItems"];
    /** flex CSS shorthand properties */
    flex?: React.CSSProperties["flex"];
    /** Sets the gap between grids */
    gap?: number | "small" | "middle" | "medium" | "large";
    /** custom element type */
    component?: AntdFlexProps["component"];
}

export interface ColProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Flex layout style */
    flex?: AntdColProps["flex"];
    /** Raster number of cells to occupy, 0 corresponds to display: none */
    span?: AntdColProps["span"];
    /** Raster order */
    order?: AntdColProps["order"];
    /** The number of cells to offset Col from the left */
    offset?: AntdColProps["offset"];
    /** The number of cells that raster is moved to the right */
    push?: AntdColProps["push"];
    /** The number of cells that raster is moved to the left */
    pull?: AntdColProps["pull"];
    /** Set the prefixCls of component. */
    prefixCls?: string;
    /** Responsive config for extra small screens. */
    xs?: AntdColProps["xs"];
    /** Responsive config for small screens. */
    sm?: AntdColProps["sm"];
    /** Responsive config for medium screens. */
    md?: AntdColProps["md"];
    /** Responsive config for large screens. */
    lg?: AntdColProps["lg"];
    /** Responsive config for extra large screens. */
    xl?: AntdColProps["xl"];
    /** Responsive config for extra extra large screens. */
    xxl?: AntdColProps["xxl"];
    /** Responsive config for extra extra extra large screens. */
    xxxl?: AntdColProps["xxxl"];
}

export interface RowProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Spacing between grids, could be a number or a object like { xs: 8, sm: 16, md: 24}. Or you can use array to make horizontal and vertical spacing work at the same time [horizontal, vertical] */
    gutter?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Vertical alignment */
    align?: AntdRowProps["align"];
    /** Horizontal arrangement */
    justify?: AntdRowProps["justify"];
    /** Auto wrap line */
    wrap?: AntdRowProps["wrap"];
    /** Set the prefixCls of component. */
    prefixCls?: string;
}

export interface LayoutProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The suffixCls of component */
    suffixCls?: AntdLayoutProps["suffixCls"];
    /** Whether contain Sider in children, don't have to assign it normally. Useful in ssr avoid style flickering */
    hasSider?: AntdLayoutProps["hasSider"];
}

export interface SiderProps extends DashBaseProps, CommonProps, PersistenceProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Whether sider can be collapsed */
    collapsible?: AntdSiderProps["collapsible"];
    /** To set the current status */
    collapsed?: AntdSiderProps["collapsed"];
    /** To set the initial status */
    defaultCollapsed?: AntdSiderProps["defaultCollapsed"];
    /** Reverse direction of arrow, for a sider that expands from the right     */
    reverseArrow?: AntdSiderProps["reverseArrow"];
    /** To customize the styles of the special trigger that appears when collapsedWidth is 0 */
    zeroWidthTriggerStyle?: AntdSiderProps["zeroWidthTriggerStyle"];
    /** Specify the customized trigger, set to null to hide the trigger */
    trigger?: React.ReactNode;
    /** Width of the sidebar */
    width?: AntdSiderProps["width"];
    /** Width of the collapsed sidebar, by setting to 0 a special trigger will appear */
    collapsedWidth?: AntdSiderProps["collapsedWidth"];
    /** Breakpoints of the responsive layout */
    breakpoint?: AntdSiderProps["breakpoint"];
    /** Color theme of the sidebar */
    theme?: AntdSiderProps["theme"];
    /** Whether the responsive breakpoint is currently broken. */
    breakpointBroken?: boolean;
    /** Collapse trigger type emitted by Ant Design. */
    collapseType?: "clickTrigger" | "responsive";
    /** An integer that represents the number of times this sider collapsed state changed. */
    n_collapses?: number;
    /** An integer that represents the number of times this sider breakpoint state changed. */
    n_breakpoints?: number;
    /** Semantic DOM class. */
    classNames?: AntdSiderProps["classNames"];
    /** Semantic DOM style. */
    styles?: AntdSiderProps["styles"];
}

export interface SpaceProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The space size */
    size?: AntdSpaceProps["size"];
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
    /** Semantic DOM class. */
    classNames?: AntdSpaceProps["classNames"];
    /** Semantic DOM style. */
    styles?: AntdSpaceProps["styles"];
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
    /** The children of this component */
    children?: React.ReactNode;
    /** Layout orientation */
    orientation?: AntdSplitterProps["orientation"];
    /** Set vertical layout */
    vertical?: AntdSplitterProps["vertical"];
    /** Custom dragger icon */
    draggerIcon?: React.ReactNode;
    /** Collapse configuration */
    collapsible?: AntdSplitterProps["collapsible"];
    /** Custom collapsible icon */
    collapsibleIcon?: AntdSplitterProps["collapsibleIcon"];
    /** Whether to destroy hidden panel content */
    destroyOnHidden?: AntdSplitterProps["destroyOnHidden"];
    /** Whether to enable lazy loading */
    lazy?: AntdSplitterProps["lazy"];
    /** Current panel sizes emitted by resize events */
    sizes?: number[];
    /** Current panel collapsed states emitted by collapse events */
    collapsed?: boolean[];
    /** Dragger double-clicked panel index */
    draggerDoubleClickIndex?: number;
    /** An integer that represents the number of times panels resized */
    n_resizes?: number;
    /** An integer that represents the number of times panel resize started */
    n_resize_starts?: number;
    /** An integer that represents the number of times panel resize ended */
    n_resize_ends?: number;
    /** An integer that represents the number of times panel collapse changed */
    n_collapses?: number;
    /** An integer that represents the number of times dragger was double clicked */
    n_dragger_double_clicks?: number;
    /** Semantic DOM class. */
    classNames?: AntdSplitterProps["classNames"];
    /** Semantic DOM style. */
    styles?: AntdSplitterProps["styles"];
}

export interface PanelProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Minimum threshold support number for px or 'percent%' usage */
    min?: AntdPanelProps["min"];
    /** Maximum threshold support number for px or 'percent%' usage */
    max?: AntdPanelProps["max"];
    /** Controlled panel size support number for px or 'percent%' usage     */
    size?: AntdPanelProps["size"];
    /** Quick folding */
    collapsible?: AntdPanelProps["collapsible"];
    /** Whether to enable drag and drop     */
    resizable?: AntdPanelProps["resizable"];
    /** Initial panel size support number for px or 'percent%' usage */
    defaultSize?: AntdPanelProps["defaultSize"];
    /** Whether to destroy hidden panel content */
    destroyOnHidden?: AntdPanelProps["destroyOnHidden"];
}

export interface MasonryProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Masonry item definitions */
    items?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Number of columns in the masonry grid layout */
    columns?: AntdMasonryProps["columns"];
    /** Spacing between items */
    gutter?: AntdMasonryProps["gutter"];
    /** Whether to recalculate layout when item content resizes */
    fresh?: AntdMasonryProps["fresh"];
    /** Semantic DOM class. */
    classNames?: AntdMasonryProps["classNames"];
    /** Semantic DOM style. */
    styles?: AntdMasonryProps["styles"];
    /** Layout order emitted by Ant Design when item column placement changes */
    layout?: Array<Record<string, unknown>>;
    /** An integer that represents the number of times masonry layout changed */
    n_layout_changes?: number;
}
