import React from "react";
import { AccessibleAllowClearConfig, AutoFocusProps, DisabledProps, SemanticDOMProps } from "props/shared/common";
import { DebounceProps, PersistenceProps } from "props/shared/dash";
import { AntdComponentProps, JSONValue, Size } from "props/shared/antd";

export interface InputProps
    extends AntdComponentProps, PersistenceProps, DisabledProps, AutoFocusProps, DebounceProps, SemanticDOMProps {
    /** Current value of the component. */
    value?: string;
    /** Placeholder text. */
    placeholder?: string;
    /** Whether to allow clearing. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Maximum character count. */
    maxLength?: number;
    /** Whether to show character count. */
    showCount?: boolean | Record<string, JSONValue>;
    /** Character-count configuration. */
    count?: Record<string, JSONValue>;
    /** Input prefix. */
    prefix?: React.ReactNode;
    /** Input suffix. */
    suffix?: React.ReactNode;
    /** Browser autocomplete behavior. */
    autoComplete?: string;
    /** Initial uncontrolled input value. */
    defaultValue?: string;
    /** Whether the input value is read-only. */
    readOnly?: boolean;
    /** Input size. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Native HTML input type. */
    type?: string;
}
