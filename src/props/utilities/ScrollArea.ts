import type React from "react";
import type { DashBaseProps, DashStyle } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

interface ScrollAreaCommand {
    /** Horizontal offset in pixels, using the browser's scrollLeft coordinates. */
    left?: number;
    /** Vertical offset in pixels. */
    top?: number;
    /** Vertical edge to scroll to. Ignored when top is provided. */
    position?: "top" | "bottom";
    /** ID of a descendant to scroll to. Takes precedence over position and offsets when found. */
    target?: DashBaseProps["id"];
    /** Vertical alignment for the target. Defaults to nearest. */
    align?: "start" | "center" | "end" | "nearest";
    /** Move immediately or animate. Omit to use the smooth setting. */
    behavior?: "auto" | "instant" | "smooth";
    /** Change this identifier to repeat an otherwise identical command. */
    requestId?: string | number;
}

interface ScrollAreaPosition {
    /** Current horizontal offset, which can be negative in RTL. */
    scrollLeft: number;
    /** Current vertical offset. */
    scrollTop: number;
    /** Width of the scrollable content. */
    scrollWidth: number;
    /** Height of the scrollable content. */
    scrollHeight: number;
    /** Width of the viewport. */
    clientWidth: number;
    /** Height of the viewport. */
    clientHeight: number;
}

export interface ScrollAreaProps extends DashBaseProps {
    /** Content inside the scrollable viewport. */
    children?: React.ReactNode;
    /** Allowed scroll directions. Defaults to vertical. */
    orientation?: "vertical" | "horizontal" | "both";
    /** Native scrollbar visibility. Hover also reveals the thumb on keyboard focus. */
    scrollbar?: "auto" | "always" | "hover" | "hidden";
    /** Scrollbar thickness in pixels where supported. Defaults to 6. */
    scrollbarSize?: number;
    /** Use smooth scrolling for scrollTo commands unless reduced motion is requested. */
    smooth?: boolean;
    /** Distance from the top that starts the top boundary, in pixels. Defaults to 0. */
    topThreshold?: number;
    /** Distance from the bottom for both atBottom and autoScroll, in pixels. Defaults to 0. */
    bottomThreshold?: number;
    /** Follow newly appended content while at the bottom; pause when scrolled away. */
    autoScroll?: boolean;
    /** Preserve the first visible content element when content is inserted or resized above it. */
    preserveScroll?: boolean;
    /** Whether vertical automatic following is enabled and currently active (output). */
    following?: boolean;
    /** Scroll to a position. Change requestId to repeat a command. */
    scrollTo?: ScrollAreaCommand;
    /** Class names for the viewport root and its content wrapper. */
    classNames?: { root?: string; content?: string };
    /** Styles for the viewport root and its content wrapper. */
    styles?: { root?: DashStyle; content?: DashStyle };
    /** Whether the viewport is within the vertical top threshold (output). */
    atTop?: boolean;
    /** Whether the viewport is within the vertical bottom threshold (output). */
    atBottom?: boolean;
    /** Number of scroll transitions into the top threshold after mounting. */
    n_top_reaches?: number;
    /** Number of scroll transitions into the bottom threshold after mounting. */
    n_bottom_reaches?: number;
    /** Latest scroll geometry, published only when subscribed to the scroll event. */
    scrollPosition?: ScrollAreaPosition;
    /** Latest vertical scroll progress from 0 to 1; horizontal progress in horizontal mode. */
    scrollProgress?: number;
    /** Subscribe to scroll, topReach or bottomReach. Scroll supports throttling or debouncing. */
    events?: EventSubscriptions;
    /** Latest subscribed event. */
    eventData?: DashEventData;
}
