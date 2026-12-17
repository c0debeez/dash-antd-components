import type { FunctionProps } from "./common";

export interface JsonDisplayProps {
    /** Row density. Defaults to middle. */
    size?: "small" | "middle" | "large";
    /** Draw a border. Defaults to true. */
    bordered?: boolean;
    /** Scroll viewport height in pixels. */
    height?: number;
    /** Maximum scroll viewport height in pixels. */
    maxHeight?: number;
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
    /** Sort object keys alphabetically or with a named comparator (a, b). */
    sortKeys?: boolean | FunctionProps;
    /** Initially expanded levels. Defaults to 1. */
    defaultExpandDepth?: number;
    /** Initially open every branch. */
    defaultExpandAll?: boolean;
    /** Open JSON Pointers. The root pointer is the empty string. */
    expandedKeys?: string[];
    /** Allow expansion controls on nested collections. Defaults to true. */
    expandable?: boolean;
    /** Lock every branch open. */
    allExpanded?: boolean;
    /** Enable copying JSON. Defaults to true. */
    copyable?: boolean;
    /** Include the copy-all action. Defaults to true. */
    showCopyAll?: boolean;
    /** Group arrays above this length. Defaults to 100; false disables grouping. */
    groupArraysAfterLength?: number | false;
    /** Shorten strings above this length. Defaults to 120; false disables shortening. */
    collapseStringsAfterLength?: number | false;
    /** Entries per page in each collection. Defaults to 100; false shows all. */
    maxDisplayLength?: number | false;
    /** Window rows in a fixed height viewport. Defaults to true. */
    virtual?: boolean;
    /** Spaces per indentation level when copying. Defaults to 2. */
    copyIndent?: number;
    /** Highlight JSON Pointer paths as added, removed or changed. */
    highlightItems?: Record<string, "added" | "removed" | "changed">;
    /** Override action and status labels by name. */
    labels?: Record<string, string>;
    /** Selected path, with numeric array indices. */
    selectedPath?: Array<string | number>;
}
