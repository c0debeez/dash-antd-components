/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import {
    AccessibleAllowClearConfig,
    AutoFocusProps,
    DisabledProps,
    FunctionProps,
    SemanticDOMProps,
} from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, JSONValue, OptionsProps, Size } from "props/shared/antd";

export interface MentionsProps
    extends
        AntdComponentProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OptionsProps,
        SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Mention prefix. */
    prefix?: string | string[];
    /** Split text. */
    split?: string;
    /** Whether to allow clearing. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Automatically resize the textarea. */
    autoSize?: boolean | { minRows?: number; maxRows?: number };
    /** Initial uncontrolled mentions value. */
    defaultValue?: string;
    /** Whether or how mention options are filtered. */
    filterOption?: boolean | any;
    /** Named function reference returning the popup container. */
    getPopupContainer?: any;
    /** Placement of the suggestions popup. */
    placement?: "top" | "bottom";
    /** Whether suggestions are loading. */
    loading?: boolean;
    /** Content displayed when no suggestion matches. */
    notFoundContent?: React.ReactNode;
    /** Named function reference used to render the suggestions popup. */
    popupRender?: FunctionProps;
    /** Whether the mentions input is read-only. */
    readOnly?: boolean;
    /** Visible number of text rows. */
    rows?: number;
    /** Validation status. */
    status?: "error" | "warning" | "success" | "validating";
    /** Mentions input size. */
    size?: Size;
    /** Named function used to validate search text. */
    validateSearch?: FunctionProps;
    /** Current search text. */
    searchValue?: string;
    /** Prefix associated with the current search. */
    searchPrefix?: string;
    /** Most recently selected option. */
    selectedOption?: Record<string, JSONValue>;
    /** Prefix associated with the selected option. */
    selectedPrefix?: string;
    /** Latest resize dimensions. */
    resizeInfo?: { width?: number; height?: number };
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}
