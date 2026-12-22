import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DashStyle } from "props/shared/dash";
import { DataDisplayBaseProps, Key } from "./common";

export interface ListyGroup {
    /** Named function that returns the group key for an item. */
    key: FunctionProps;
    /** Named function that renders a group heading from its key and items. */
    title: FunctionProps;
}

export type ListyScrollToConfig =
    | number
    | null
    | { top?: number; left?: number }
    | { key: Key; align?: "top" | "bottom" | "auto"; offset?: number }
    | { groupKey: Key; align?: "top" | "bottom" | "auto"; offset?: number };

export interface ListyItem {
    /** Dash content rendered when itemRender is omitted. */
    children?: React.ReactNode;
    /** Additional application data used for keys, grouping, and callbacks. */
    [key: string]: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}

export interface ListyProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Data source. Each item may carry a Dash component in children or another field selected by itemRender. */
    items?: ListyItem[];
    /** Height of the scroll container. */
    height?: number;
    /** Content width for horizontal scrolling in a virtual list. */
    scrollWidth?: number;
    /** Whether list rows highlight on hover. */
    rowHoverable?: boolean;
    /** Item component field name, or a named render function. Defaults to the children field. */
    itemRender?: string | FunctionProps;
    /** Item key field name or a named key getter receiving (item, index). */
    rowKey: string | FunctionProps;
    /** Group key and group heading render functions. */
    group?: ListyGroup;
    /** Whether group headings stick to the top while scrolling. Default: false */
    sticky?: boolean;
    /** Whether to render only visible rows. Requires height. Default: false */
    virtual?: boolean;
    /** Latest JSON-safe scroll metrics reported by the list. */
    scrollPosition?: { scrollTop: number; clientHeight: number; scrollHeight: number };
    /** Imperative scroll request: pixel offset, absolute position, item key, or group key. */
    scrollTo?: ListyScrollToConfig;
    /** Semantic DOM classes for root, item, and groupHeader, or a named function reference. */
    classNames?: Partial<Record<"root" | "item" | "groupHeader", string>> | FunctionProps;
    /** Semantic DOM styles for root, item, and groupHeader, or a named function reference. */
    styles?: Partial<Record<"root" | "item" | "groupHeader", DashStyle>> | FunctionProps;
}
