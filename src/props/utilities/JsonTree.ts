import type React from "react";
import type { JsonDisplayProps } from "props/shared/json";
import type { FunctionProps } from "props/shared/common";
import type { DashBaseProps, DashStyle, PersistenceProps } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

export interface JsonTreeProps extends DashBaseProps, PersistenceProps, JsonDisplayProps {
    /** Required JSON document, including primitive values and null. Updated after edits. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Root label. Defaults to root; false hides the label. */
    rootName?: string | false;
    /** Quote object keys. */
    showKeyQuotes?: boolean;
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
    /** Delay search and searchValue updates after typing, in milliseconds. Defaults to 0. */
    debounce?: number;
    /** Search input placeholder. */
    searchPlaceholder?: string;
    /** Highlight matches (default) or filter unrelated rows. */
    searchMode?: "highlight" | "filter";
    /** Match keys, scalar values or both (default). */
    searchTarget?: "key" | "value" | "both";
    /** Include expand and collapse all actions. Defaults to true. */
    showExpandAll?: boolean;
    /** Enable value editing or authorize with a named function receiving path, pathSegments, key and value. */
    editable?: boolean | FunctionProps;
    /** Enable structural actions globally or individually. */
    structuralEdits?: boolean | { add?: boolean; remove?: boolean; rename?: boolean; reorder?: boolean };
    /** Named function receiving path, pathSegments, key and value; return added, removed or changed. Explicit highlightItems take priority. */
    highlightNode?: FunctionProps;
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
