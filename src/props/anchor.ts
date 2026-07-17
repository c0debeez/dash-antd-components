import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps } from "props/dash";

export interface AnchorLinkItemBaseProps {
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
}

export interface AnchorLinkItemProps extends AnchorLinkItemBaseProps {
    /** The children items of the Anchor item */
    children?: AnchorLinkItemBaseProps[];
}

export interface AnchorProps extends CommonProps, DashBaseProps {
    /** Pixels to offset from top when calculating position of scroll */
    offsetTop?: number;
    /** Bounding distance of anchor area */
    bounds?: number;
    /** Fixed mode of Anchor */
    affix?: boolean | { offsetTop?: number; offsetBottom?: number };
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
