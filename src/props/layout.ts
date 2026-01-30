import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";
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
} from "antd";
import type { PanelProps as AntdPanelProps } from "antd/es/splitter/interface";

export interface DividerProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The position of title inside divider */
    orientation?: AntdDividerProps["orientation"];
    /** Whether the divider is vertical */
    vertical?: AntdDividerProps["vertical"];
    /** The placement of the title inside the divider */
    titlePlacement?: AntdDividerProps["titlePlacement"];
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
    gap?: AntdFlexProps["gap"];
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
}

export interface RowProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Spacing between grids, could be a number or a object like { xs: 8, sm: 16, md: 24}. Or you can use array to make horizontal and vertical spacing work at the same time [horizontal, vertical] */
    gutter?: AntdRowProps["gutter"];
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

export interface SiderProps extends DashBaseProps, CommonProps {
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
}

export interface SpaceProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The space size */
    size?: AntdSpaceProps["size"];
    /** Set vertical layout */
    vertical?: AntdSpaceProps["vertical"];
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

export interface SplitterProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Layout orientation */
    orientation?: AntdSplitterProps["orientation"];
    /** Set vertical layout */
    vertical?: AntdSplitterProps["vertical"];
    /** Custom dragger icon */
    draggerIcon?: React.ReactNode;
    /** Custom collapsible icon */
    collapsibleIcon?: AntdSplitterProps["collapsibleIcon"];
    /** Whether to enable lazy loading */
    lazy?: AntdSplitterProps["lazy"];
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
}
