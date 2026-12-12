import type React from "react";
import type { DashBaseProps, PersistenceProps } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

type Handle = "n" | "ne" | "e" | "se" | "s" | "sw" | "w" | "nw";

export interface GridLayoutItem {
    /** Stable key matching itemKeys or a child string id. */
    i: string;
    /** Zero-based column. */
    x: number;
    /** Zero-based row. */
    y: number;
    /** Width in columns. */
    w: number;
    /** Height in rows. */
    h: number;
    /** Minimum width in columns. */
    minW?: number;
    /** Maximum width in columns. */
    maxW?: number;
    /** Minimum height in rows. */
    minH?: number;
    /** Maximum height in rows. */
    maxH?: number;
    /** Lock position and size. */
    static?: boolean;
    /** Override dragging for this item. */
    isDraggable?: boolean;
    /** Override resizing for this item. */
    isResizable?: boolean;
    /** Override resize directions for this item. */
    resizeHandles?: Handle[];
}

export interface GridLayoutProps extends DashBaseProps, PersistenceProps {
    /** Dashboard panels. Give each a unique string id or supply itemKeys. */
    children?: React.ReactNode;
    /** Explicit stable keys in child order, including for pattern IDs. */
    itemKeys?: string[];
    /** Fixed-mode layout, updated after drag or resize. */
    layout?: GridLayoutItem[];
    /** Responsive layouts by breakpoint. Missing layouts are inferred. */
    layouts?: Record<string, GridLayoutItem[]>;
    /** Current responsive layout (output). */
    currentLayout?: GridLayoutItem[];
    /** Active container breakpoint (output). */
    breakpoint?: string;
    /** Columns, or column counts by breakpoint. */
    cols?: number | Record<string, number>;
    /** Row height in pixels. */
    rowHeight?: number;
    /** Horizontal and vertical gaps in pixels. */
    margin?: number[];
    /** Horizontal and vertical inner padding in pixels. */
    containerPadding?: number[];
    /** Fit the container height to its rows. */
    autoSize?: boolean;
    /** Maximum number of rows for user operations. */
    maxRows?: number;
    /** Select layouts by container width. */
    responsive?: boolean;
    /** Minimum widths by breakpoint name in pixels. */
    breakpoints?: Record<string, number>;
    /** Enable dragging. */
    draggable?: boolean;
    /** Enable resizing. */
    resizable?: boolean;
    /** CSS selector for a drag handle. */
    dragHandle?: string;
    /** CSS selector for elements excluded from dragging. */
    dragCancel?: string;
    /** Keep dragging within the grid. */
    bounded?: boolean;
    /** Directions of resize handles. */
    resizeHandles?: Handle[];
    /** Direction for packing empty space. */
    compactType?: "vertical" | "horizontal" | "none";
    /** Block moves into occupied space unless overlap is enabled. */
    preventCollision?: boolean;
    /** Permit panels to overlap. */
    allowOverlap?: boolean;
    /** Subscribe to dragStart, dragStop, resizeStart, resizeStop or breakpointChange. */
    events?: EventSubscriptions;
    /** Latest subscribed event. */
    eventData?: DashEventData;
}
