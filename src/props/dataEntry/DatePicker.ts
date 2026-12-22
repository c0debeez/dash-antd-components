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
import {
    AntdComponentProps,
    ControlledValueProps,
    JSONValue,
    OpenStateProps,
    Placement,
    Size,
} from "props/shared/antd";

export interface DatePickerProps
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
    /** Picker type. */
    picker?: "date" | "week" | "month" | "quarter" | "year";
    /** Date display and parsing format: a string, format list, mask configuration, or named function reference. */
    format?: any;
    /** Additional picker footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Whether to show time picker. */
    showTime?: any;
    /** Whether the selected date can be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Custom suffix content. Prefer this to suffixIcon. */
    suffix?: React.ReactNode;
    /** Whether the picker popup is initially open. */
    defaultOpen?: boolean;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Component-level picker locale configuration. */
    locale?: Record<string, JSONValue>;
    /** Named function reference used to determine disabled dates. */
    disabledDate?: any;
    /** Named function reference used to determine disabled times. */
    disabledTime?: any;
    /** Whether direct text entry is disabled. */
    inputReadOnly?: boolean;
    /** Earliest selectable date, serialized as a date string. */
    minDate?: string;
    /** Latest selectable date, serialized as a date string. */
    maxDate?: string;
    /** Whether multiple dates can be selected. */
    multiple?: boolean;
    /** Whether selection requires explicit confirmation. */
    needConfirm?: boolean;
    /** Whether multiple selected dates are ordered automatically. */
    order?: boolean;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Initial calendar panel value. */
    defaultPickerValue?: JSONValue;
    /** Controlled calendar panel value. */
    pickerValue?: JSONValue;
    /** Keep invalid input text when the field loses focus. */
    preserveInvalidOnBlur?: boolean;
    /** Controlled panel mode. */
    mode?: "time" | "date" | "week" | "month" | "quarter" | "year" | "decade";
    /** Preview value displayed while navigating the panel. */
    previewValue?: JSONValue;
    /** Content rendered before the date input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom previous-year icon. */
    superPrevIcon?: React.ReactNode;
    /** Custom previous-panel icon. */
    prevIcon?: React.ReactNode;
    /** Custom next-panel icon. */
    nextIcon?: React.ReactNode;
    /** Custom next-year icon. */
    superNextIcon?: React.ReactNode;
    /** Named cell rendering function. */
    cellRender?: FunctionProps;
    /** Named panel rendering function. */
    panelRender?: FunctionProps;
    /** Named tag rendering function used by multiple selection. */
    tagRender?: FunctionProps;
    /** Named component factories for picker panels and footer buttons. */
    components?: PickerComponents;
    /** Placement of the picker popup. */
    placement?: Placement;
    /** Preset date definitions. Values may be serialized dates or named functions that return a date. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset date value or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Whether to show the Now shortcut. */
    showNow?: boolean;
    /** Whether to display week numbers. */
    showWeek?: boolean;
    /** Size of the date input. */
    size?: Size;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}
