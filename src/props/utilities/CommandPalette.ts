import type React from "react";
import type { FunctionProps } from "props/shared/common";
import type { DashBaseProps } from "props/shared/dash";

export interface CommandPaletteItem {
    /** Unique key within the command palette. */
    key: string;
    /** Content displayed for the command or group. */
    label: React.ReactNode;
    /** Icon displayed before the label. */
    icon?: React.ReactNode;
    /** Supplementary content displayed after the label. */
    extra?: React.ReactNode;
    /** Additional case-insensitive search terms. Include a text label here when label is a component. */
    keywords?: string[];
    /** Prevent this command or group from being selected. */
    disabled?: boolean;
    /** Group heading rather than a selectable command. Items with children are also treated as groups. */
    type?: "group";
    /** Commands in this group. */
    children?: CommandPaletteItem[];
}

export interface CommandPaletteProps extends DashBaseProps {
    /** Inline search results or a modal command palette. Default: inline. */
    mode?: "inline" | "modal";
    /** Commands and optional groups. */
    items?: CommandPaletteItem[];
    /** Whether the results panel or dialog is open. */
    open?: boolean;
    /** Current search query. */
    searchValue?: string;
    /** Search field placeholder. */
    placeholder?: string;
    /** Accessible search field name when the placeholder is not suitable as a label. */
    inputLabel?: string;
    /** Title for the modal command palette. */
    title?: string;
    /** Optional keyboard shortcut, for example "mod+k". No shortcut is registered by default. */
    shortcut?: string | false;
    /** Display the configured shortcut next to the input. Default: true. */
    showShortcut?: boolean;
    /** Ant Design input class, applied before the input is wrapped. */
    inputClassName?: string;
    /** Leading content in the input. */
    inputPrefix?: React.ReactNode;
    /** Named clientside renderer that receives the input element and returns a wrapper containing it. */
    inputRender?: FunctionProps;
    /** Extra class name for the shortcut hint. */
    shortcutClassName?: string;
    /** Extra class name for the results panel. */
    listClassName?: string;
    /** Filter locally, show all supplied results (false), or use a named function of (query, item). Default: true. */
    filterOption?: boolean | FunctionProps;
    /** Milliseconds to wait before publishing edits to searchValue. Local filtering is immediate. Default: 0. */
    debounce?: number;
    /** Display a loading state instead of results while a search is in progress. */
    loading?: boolean;
    /** Prevent opening the palette or selecting commands. */
    disabled?: boolean;
    /** Focus the search field when the palette opens. Default: true. */
    autoFocus?: boolean;
    /** Close the palette when a command is selected. Default: true. */
    closeOnSelect?: boolean;
    /** Clear the search query when a command is selected. Default: true. */
    clearOnSelect?: boolean;
    /** Content shown when there are no matching commands. */
    emptyText?: React.ReactNode;
    /** Maximum results panel height in pixels. Default: 360. */
    maxHeight?: number;
    /** Currently highlighted command key, or null if no command is highlighted. */
    activeKey?: string | null;
    /** Most recently selected command key. */
    selectedKey?: string;
    /** Number of command selections. */
    n_selects?: number;
}
