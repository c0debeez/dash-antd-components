import { CommonProps } from "./common";
import { DashBaseProps } from "./dash";
import React from "react";
import type { AnyObject, LiteralUnion } from "antd/es/_util/type";
import type { SizeType } from "antd/es/config-provider/SizeContext";
import { ColSize } from "antd/es/grid/col";
import type { Gutter } from "antd/es/grid/row";
import { SiderTheme } from "antd/es/layout/Sider";
import { SpaceSize } from "antd/es/space";

type ColSpanType = number | string;
type FlexType = number | LiteralUnion<"none" | "auto">;
type Responsive = "xxl" | "xl" | "lg" | "md" | "sm" | "xs";
type ResponsiveLike<T> = { [key in Responsive]?: T };
type RowAlign = "top" | "middle" | "bottom" | "stretch";
type RowJustify = "start" | "end" | "center" | "space-around" | "space-between" | "space-evenly";
type ResponsiveAligns = ResponsiveLike<RowAlign>;
type ResponsiveJustify = ResponsiveLike<RowJustify>;

export interface DividerProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The direction type of divider */
    type?: "horizontal" | "vertical";
    /** The position of title inside divider */
    orientation?: "left" | "right" | "center";
    /** The margin-left/right between the title and its closest border, while the orientation must be left or right, If a numeric value of type string is provided without a unit, it is assumed to be in pixels (px) by default. */
    orientationMargin?: string | number;
    /** Whether line is dashed */
    dashed?: boolean;
    /** Whether line is dashed, dotted or solid */
    variant?: "dashed" | "dotted" | "solid";
    /** Divider text show as plain style */
    plain?: boolean;
}

export interface FlexProps<P = AnyObject> extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Is direction of the flex vertical, use flex-direction: column */
    vertical?: boolean;
    /** Set whether the element is displayed in a single line or in multiple lines */
    wrap?: boolean | React.CSSProperties["flexWrap"];
    /** Sets the alignment of elements in the direction of the main axis */
    justify?: React.CSSProperties["justifyContent"];
    /** Sets the alignment of elements in the direction of the cross axis */
    align?: React.CSSProperties["alignItems"];
    /** flex CSS shorthand properties */
    flex?: React.CSSProperties["flex"];
    /** Sets the gap between grids */
    gap?: React.CSSProperties["gap"] | SizeType;
    /** custom element type */
    component?: React.ComponentType<P> | string;
}

export interface ColProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Flex layout style */
    flex?: FlexType;
    /** Raster number of cells to occupy, 0 corresponds to display: none */
    span?: ColSpanType;
    /** Raster order */
    order?: ColSpanType;
    /** The number of cells to offset Col from the left */
    offset?: ColSpanType;
    /** The number of cells that raster is moved to the right */
    push?: ColSpanType;
    /** The number of cells that raster is moved to the left */
    pull?: ColSpanType;
    /** screen < 576px and also default setting, could be a span value or an object containing above props */
    xs?: ColSpanType | ColSize;
    /** screen ≥ 576px, could be a span value or an object containing above props */
    sm?: ColSpanType | ColSize;
    /** screen ≥ 768px, could be a span value or an object containing above props */
    md?: ColSpanType | ColSize;
    /** screen ≥ 992px, could be a span value or an object containing above props */
    lg?: ColSpanType | ColSize;
    /** screen ≥ 1200px, could be a span value or an object containing above props */
    xl?: ColSpanType | ColSize;
    /** screen ≥ 1600px, could be a span value or an object containing above props */
    xxl?: ColSpanType | ColSize;
    /** Set the prefixCls of component. */
    prefixCls?: string;
}

export interface RowProps extends DashBaseProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Spacing between grids, could be a number or a object like { xs: 8, sm: 16, md: 24}. Or you can use array to make horizontal and vertical spacing work at the same time [horizontal, vertical] */
    gutter?: Gutter | [Gutter, Gutter];
    /** Vertical alignment */
    align?: RowAlign | ResponsiveAligns;
    /** Horizontal arrangement */
    justify?: RowJustify | ResponsiveJustify;
    /** Set the prefixCls of component. */
    prefixCls?: string;
    /** Auto wrap line */
    wrap?: boolean;
}

export interface LayoutProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The suffixCls of component */
    suffixCls?: string;
    /** Whether contain Sider in children, don't have to assign it normally. Useful in ssr avoid style flickering */
    hasSider?: boolean;
}

export interface SiderProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Whether sider can be collapsed */
    collapsible?: boolean;
    /** To set the current status */
    collapsed?: boolean;
    /** To set the initial status */
    defaultCollapsed?: boolean;
    /** Reverse direction of arrow, for a sider that expands from the right     */
    reverseArrow?: boolean;
    /** To customize the styles of the special trigger that appears when collapsedWidth is 0 */
    zeroWidthTriggerStyle?: React.CSSProperties;
    /** Specify the customized trigger, set to null to hide the trigger */
    trigger?: React.ReactNode;
    /** Width of the sidebar */
    width?: number | string;
    /** Width of the collapsed sidebar, by setting to 0 a special trigger will appear */
    collapsedWidth?: number | string;
    /** Breakpoints of the responsive layout */
    breakpoint?: "xs" | "sm" | "md" | "lg" | "xl" | "xxl";
    /** Whether to breakpoint is broken */
    breakpointBroken?: boolean;
    /** Color theme of the sidebar */
    theme?: SiderTheme;
}

export interface SpaceProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** The space size */
    size?: SpaceSize | [SpaceSize, SpaceSize];
    /** The space direction */
    direction?: "horizontal" | "vertical";
    /** align items */
    align?: "start" | "end" | "center" | "baseline";
    /** Set split element */
    split?: React.ReactNode;
    /** Auto wrap line, when horizontal effective */
    wrap?: boolean;
    /** Semantic DOM class. */
    classNames?: {
        item: string;
    };
    /** Semantic DOM style. */
    styles?: {
        item: React.CSSProperties;
    };
}

export interface SpaceCompactProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Set child component size */
    size?: SizeType;
    /** Set direction of layout */
    direction?: "horizontal" | "vertical";
    /** Option to fit width to its parent's width */
    block?: boolean;
}

export interface SplitterProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Layout direction */
    layout?: "horizontal" | "vertical";
}

export interface PanelProps extends DashBaseProps, CommonProps {
    /** The children of this component */
    children?: React.ReactNode;
    /** Minimum threshold support number for px or 'percent%' usage */
    min?: number | string;
    /** Maximum threshold support number for px or 'percent%' usage */
    max?: number | string;
    /** Controlled panel size support number for px or 'percent%' usage     */
    size?: number | string;
    /** Quick folding */
    collapsible?:
        | boolean
        | {
              start?: boolean;
              end?: boolean;
          };
    /** Whether to enable drag and drop     */
    resizable?: boolean;
    /** Initial panel size support number for px or 'percent%' usage */
    defaultSize?: number | string;
}
