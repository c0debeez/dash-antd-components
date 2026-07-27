import React from "react";
import type { FunctionReference } from "props/button";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface AnchorLinkItemProps {
    /** The unique identifier of the Anchor Link */
    key: React.Key;
    /** The target of hyperlink */
    href: string;
    /** Specifies where to display the linked URL */
    target?: string;
    /** The content of hyperlink */
    title: React.ReactNode;
    /** Set the prefixCls of component. */
    prefixCls?: string;
    /** Classname of the anchor link */
    className?: string;
    /** Replace item href in browser history instead of pushing it */
    replace?: boolean;
    /** Scroll offset for this item. Overrides the Anchor targetOffset. */
    targetOffset?: number;
    /** The children items of the Anchor item */
    children?: AnchorLinkItemProps[];
}

export interface AnchorProps extends CommonProps, DashBaseProps {
    /** Pixels to offset from top when calculating position of scroll */
    offsetTop?: number;
    /** Bounding distance of anchor area */
    bounds?: number;
    /** Fixed mode of Anchor */
    affix?:
        | boolean
        | {
              /** Triggered when the specified offset is reached from the top of the scroll container. */
              offsetTop?: number;
              /** Triggered when the specified offset is reached from the bottom of the scroll container. */
              offsetBottom?: number;
              /** Inline style of the Affix wrapper. */
              style?: Record<string, unknown>;
              /** CSS class of the Affix wrapper. */
              className?: string;
              /** Additional root CSS class of the Affix wrapper. */
              rootClassName?: string;
              /** CSS class prefix of the Affix wrapper. */
              prefixCls?: string;
              /** Named JavaScript callback invoked when the fixed state changes. */
              onChange?: FunctionReference;
          };
    /** Whether show ink-square when affix={false} */
    showInkInFixed?: boolean;
    /** Anchor scroll offset, default as offsetTop, see example https://ant.design/components/anchor#anchor-demo-targetoffset */
    targetOffset?: number;
    /** Data configuration option content, support nesting through children */
    items?: AnchorLinkItemProps[];
    /** Set Anchor direction */
    direction?: "vertical" | "horizontal";
    /** Replace items' href in browser history instead of pushing it */
    replace?: boolean;
    /** Customize the highlighted anchor with a named JavaScript function reference. */
    getCurrentAnchor?: FunctionReference;
    /** Named JavaScript callback invoked when an anchor is clicked. */
    onClick?: FunctionReference;
    /** Named JavaScript callback invoked when the active anchor changes. */
    onChange?: FunctionReference;
    /** Customize semantic DOM class names with an object or named JavaScript function reference. */
    classNames?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Customize semantic DOM inline styles with an object or named JavaScript function reference. */
    styles?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Listen to the props of the clicked link */
    clickedLink?: string;
    /** The currently active anchor link href. */
    activeLink?: string;
    /** Number of times an anchor link was clicked. */
    n_clicks?: number;
    /** Number of times the active anchor link changed. */
    n_changes?: number;
    /** Target container of scrolling, can be a selector, default to window */
    targetContainer?: string;
}
