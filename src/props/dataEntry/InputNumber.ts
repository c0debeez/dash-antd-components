/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { AccessibleAllowClearConfig, AutoFocusProps, DisabledProps, SemanticDOMProps } from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, Size } from "props/shared/antd";

export interface InputNumberProps
    extends AntdComponentProps, ControlledValueProps, DisabledProps, AutoFocusProps, DebounceProps, SemanticDOMProps {
    /** Show a clear button, with optional icon and accessibility settings. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Number of clear-button activations. Read-only. */
    n_clear?: number;
    /** Placeholder text. */
    placeholder?: string;
    /** Minimum value. */
    min?: number | string;
    /** Maximum value. */
    max?: number | string;
    /** Step value. */
    step?: number | string;
    /** Whether to show controls. */
    controls?: boolean | { upIcon?: React.ReactNode; downIcon?: React.ReactNode };
    /** Input presentation mode. */
    mode?: "input" | "spinner";
    /** Change value on wheel. */
    changeOnWheel?: boolean;
    /** Whether a pending value is committed when focus is lost. */
    changeOnBlur?: boolean;
    /** Character used as the decimal separator. */
    decimalSeparator?: string;
    /** Initial uncontrolled numeric value. */
    defaultValue?: number | string;
    /** Named function reference used to format the displayed value. */
    formatter?: any;
    /** Whether keyboard controls are enabled. */
    keyboard?: boolean;
    /** Named function reference used to parse displayed text. */
    parser?: any;
    /** Number of decimal places retained. */
    precision?: number;
    /** Content displayed before the input value. */
    prefix?: React.ReactNode;
    /** Whether the input value is read-only. */
    readOnly?: boolean;
    /** Input size. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Whether values are represented as strings for high precision. */
    stringMode?: boolean;
    /** Content displayed after the input value. */
    suffix?: React.ReactNode;
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Value emitted by the most recent step action. */
    stepValue?: number | string | null;
    /** Metadata emitted by the most recent step action. */
    stepInfo?: {
        offset: number | string;
        type: "up" | "down";
        emitter: "handler" | "keyboard" | "keydown" | "wheel";
    };
}
