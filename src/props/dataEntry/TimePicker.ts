/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import {
    AccessibleAllowClearConfig,
    AutoFocusProps,
    DashNode,
    DisabledProps,
    FunctionProps,
    PickerComponents,
    SemanticDOMProps,
} from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, JSONValue, OpenStateProps, Placement } from "props/shared/antd";

export interface TimePickerProps
    extends
        AntdComponentProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OpenStateProps,
        SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: any;
    /** Time format. */
    format?: string;
    /** Whether to use 12-hour format. */
    use12Hours?: boolean;
    /** Whether the selected time can be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Custom suffix content. Prefer this to suffixIcon. */
    suffix?: React.ReactNode;
    /** Named component factories for picker panels and the nowButton/okButton footer buttons. */
    components?: PickerComponents;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Initial value shown when the time panel opens. */
    defaultOpenValue?: JSONValue;
    /** Controlled panel value. */
    pickerValue?: JSONValue;
    /** Preview value displayed while navigating the panel. */
    previewValue?: JSONValue;
    /** Preset time definitions. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset time value, or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Update the selected time while scrolling columns. */
    changeOnScroll?: boolean;
    /** Hide disabled time options. */
    hideDisabledOptions?: boolean;
    /** Disable direct text entry. */
    inputReadOnly?: boolean;
    /** Named function reference used to render picker cells. */
    cellRender?: any;
    /** Named function reference used to determine disabled times. */
    disabledTime?: any;
    /** Content rendered before the time input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Additional panel footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Interval between selectable hours. */
    hourStep?: number;
    /** Interval between selectable minutes. */
    minuteStep?: number;
    /** Whether selection requires explicit confirmation. */
    needConfirm?: boolean;
    /** Placement of the time picker popup. */
    placement?: Placement;
    /** Interval between selectable seconds. */
    secondStep?: number;
    /** Whether to show the Now shortcut. */
    showNow?: boolean;
    /** Size of the time input. */
    size?: "small" | "medium" | "large";
    /** Validation status. */
    status?: "error" | "warning" | "success" | "validating";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}
