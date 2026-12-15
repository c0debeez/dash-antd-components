import type React from "react";
import type { FunctionProps } from "props/shared/common";
import type { DashBaseProps, DashStyle, PersistenceProps } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

export interface JsonTreeProps extends DashBaseProps, PersistenceProps {
    /** Required JSON document, including primitive values and null. Updated after edits. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Root label. Defaults to root; false hides the label. */
    rootName?: string | false;
    /** Row density. Defaults to middle. */
    size?: "small" | "middle" | "large";
    /** Draw a border. Defaults to true. */
    bordered?: boolean;
    /** Scroll viewport height in pixels. */
    height?: number;
    /** Pixels per nesting level. Defaults to 20. */
    indentWidth?: number;
    /** Show indentation guides. Defaults to true. */
    showLine?: boolean;
    /** Number visible rows. */
    showLineNumbers?: boolean;
    /** Show collection sizes. Defaults to true. */
    showItemCount?: boolean;
    /** Label value types. */
    showValueTypes?: boolean;
    /** Quote strings. Defaults to true. */
    showQuotes?: boolean;
    /** Quote object keys. */
    showKeyQuotes?: boolean;
    /** Sort object keys alphabetically or with a named comparator (a, b). */
    sortKeys?: boolean | FunctionProps;
    /** Initially expanded levels. Defaults to 1. */
    defaultExpandDepth?: number;
    /** Initially open every branch. */
    defaultExpandAll?: boolean;
    /** Open JSON Pointers. The root pointer is the empty string. */
    expandedKeys?: string[];
    /** Allow expansion controls. Defaults to true. */
    expandable?: boolean;
    /** Lock every branch open. */
    allExpanded?: boolean;
    /** Component shown on closed branches. */
    expandIcon?: React.ReactNode;
    /** Component shown on open branches. */
    collapseIcon?: React.ReactNode;
    /** Show the toolbar. Defaults to true. */
    showToolbar?: boolean;
    /** Keep the toolbar visible while scrolling. */
    stickyHeader?: boolean;
    /** Include a search field. */
    searchable?: boolean;
    /** Current case-insensitive query. */
    searchValue?: string;
    /** Search input placeholder. */
    searchPlaceholder?: string;
    /** Highlight matches (default) or filter unrelated rows. */
    searchMode?: "highlight" | "filter";
    /** Match keys, scalar values or both (default). */
    searchTarget?: "key" | "value" | "both";
    /** Enable copying JSON. Defaults to true. */
    copyable?: boolean;
    /** Include the copy-all action. Defaults to true. */
    showCopyAll?: boolean;
    /** Include expand and collapse all actions. Defaults to true. */
    showExpandAll?: boolean;
    /** Group arrays above this length. Defaults to 100; false disables grouping. */
    groupArraysAfterLength?: number | false;
    /** Shorten strings above this length. Defaults to 120; false disables shortening. */
    collapseStringsAfterLength?: number | false;
    /** Entries per page in each collection. Defaults to 100; false shows all. */
    maxDisplayLength?: number | false;
    /** Window rows in a fixed height viewport. Defaults to true. */
    virtual?: boolean;
    /** Enable value editing or authorize with a named function receiving path, pathSegments, key and value. */
    editable?: boolean | FunctionProps;
    /** Enable structural actions globally or individually. */
    structuralEdits?: boolean | { add?: boolean; remove?: boolean; rename?: boolean; reorder?: boolean };
    /** Named function receiving path, pathSegments, key and value; return added, removed or changed. */
    highlightNode?: FunctionProps;
    /** Override action and status labels by name. */
    labels?: Record<string, string>;
    /** Selected node path, with numeric array indices. */
    selectedPath?: Array<string | number>;
    /** Subscribe to click, expand, collapse, copy, edit, add, remove, rename or reorder. */
    events?: EventSubscriptions;
    /** Latest subscribed event with JSON Pointer path and pathSegments. */
    eventData?: DashEventData;
    /** Semantic styles for tree elements. */
    styles?: {
        root?: DashStyle;
        toolbar?: DashStyle;
        search?: DashStyle;
        tree?: DashStyle;
        node?: DashStyle;
        key?: DashStyle;
        value?: DashStyle;
        string?: DashStyle;
        number?: DashStyle;
        boolean?: DashStyle;
        null?: DashStyle;
        bracket?: DashStyle;
        count?: DashStyle;
        typeBadge?: DashStyle;
        indentGuide?: DashStyle;
        lineNumber?: DashStyle;
        copyButton?: DashStyle;
        editor?: DashStyle;
        highlight?: DashStyle;
    };
    /** Semantic classNames for tree elements. */
    classNames?: {
        root?: string;
        toolbar?: string;
        search?: string;
        tree?: string;
        node?: string;
        key?: string;
        value?: string;
        string?: string;
        number?: string;
        boolean?: string;
        null?: string;
        bracket?: string;
        count?: string;
        typeBadge?: string;
        indentGuide?: string;
        lineNumber?: string;
        copyButton?: string;
        editor?: string;
        highlight?: string;
    };
}
