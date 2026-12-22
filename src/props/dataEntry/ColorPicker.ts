/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ChildrenProps, DisabledProps, FunctionProps } from "props/shared/common";
import { AntdComponentProps, ControlledValueProps, JSONValue, OpenStateProps, Placement } from "props/shared/antd";

export interface ColorPickerProps
    extends AntdComponentProps, ChildrenProps, ControlledValueProps, DisabledProps, OpenStateProps {
    /** Custom color picker trigger. */
    children?: React.ReactNode;
    /** Current color. Color objects are represented as CSS strings in Dash; gradients use an array of color and percent objects. */
    value?: any;
    /** Initial uncontrolled color value. */
    defaultValue?: any;
    /** Initial uncontrolled color format. */
    defaultFormat?: "rgb" | "hex" | "hsb";
    /** Current color format. */
    format?: "rgb" | "hex" | "hsb";
    /** Color picker mode, or the modes available to switch between. */
    mode?: "single" | "gradient" | Array<"single" | "gradient">;
    /** Whether to show the color text, or a named function reference used to render it. */
    showText?: boolean | FunctionProps;
    /** Whether the selected color can be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
    /** Whether to show the popup arrow, or its pointAtCenter configuration. */
    arrow?: boolean | { pointAtCenter?: boolean };
    /** Whether alpha is disabled. */
    disabledAlpha?: boolean;
    /** Whether users are prevented from changing the color format. */
    disabledFormat?: boolean;
    /** Whether the popup is destroyed when hidden. */
    destroyOnHidden?: boolean;
    /** Placement of the color picker popup. */
    placement?: Placement;
    /** Preset color groups displayed in the picker. */
    presets?: Array<{
        /** Preset group label. */
        label: React.ReactNode;
        /** Whether the preset group is expanded initially. */
        defaultOpen?: boolean;
        /** Stable preset group key. */
        key?: React.Key;
        /** Colors contained in the preset group. */
        colors: any[];
    }>;
    /** Named function reference used to customize the color panel. */
    panelRender?: FunctionProps;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, JSONValue> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, JSONValue> | FunctionProps;
    /** Size of the color picker trigger. */
    size?: "small" | "medium" | "large";
    /** Action that opens the color picker popup. */
    trigger?: "click" | "hover";
    /** CSS color string emitted when the latest color interaction completed. */
    completeValue?: string;
    /** Event used to synchronize value with Dash. "change" coalesces continuous updates; "changeComplete" updates only after the interaction completes. Default: change */
    valueUpdateMode?: "change" | "changeComplete";
}
