import React from "react";
import {
    AccessibleAllowClearConfig,
    AutoFocusProps,
    ChildrenProps,
    CommonProps,
    DashNode,
    DisabledProps,
    FunctionProps,
    PickerComponents,
    SemanticDOMProps,
} from "props/shared/common";

export type { FunctionProps, JSONValue } from "props/shared/common";
import { DashBaseProps, DebounceProps, PersistenceProps } from "props/shared/dash";
import type { JSONValue } from "props/shared/common";

export type CompoundProps = DashBaseProps & CommonProps;

export interface ControlledCompoundProps extends CompoundProps, PersistenceProps, DebounceProps {
    /** Controlled value. */
    value?: JSONValue;
}

export interface AddonSpaceProps extends DashBaseProps, CommonProps {
    /** Custom content rendered as a compact-layout cell. */
    children?: React.ReactNode;
}

export interface CascaderPanelProps extends ControlledCompoundProps, DisabledProps {
    /** Select parents and children independently in multiple mode. */
    checkStrictly?: boolean;
    /** Cascader options. */
    options?: JSONValue[];
    /** Whether multiple values may be selected. */
    multiple?: boolean;
    /** Expand trigger. */
    expandTrigger?: "click" | "hover";
    /** Field-name mapping. */
    fieldNames?: Record<string, string>;
    /** Enable Dash async-load events, or provide a named browser loader. */
    loadData?: boolean | FunctionProps;
    /** Named option rendering function. */
    optionRender?: FunctionProps;
    /** Selected option paths emitted after a change. Multiple mode returns one option-object array per path. */
    selectedOptions?: Array<Record<string, JSONValue>> | Array<Array<Record<string, JSONValue>>>;
}

export interface CheckboxGroupProps extends ControlledCompoundProps, ChildrenProps, DisabledProps, SemanticDOMProps {
    /** Checkbox option definitions. */
    options?: Array<
        | string
        | number
        | {
              label?: React.ReactNode;
              value: string | number | boolean;
              disabled?: boolean;
              title?: string;
              className?: string;
              style?: Record<string, JSONValue>;
          }
    >;
    /** Initial selected values when the group is uncontrolled. */
    defaultValue?: Array<string | number | boolean>;
    /** Controlled selected values. */
    value?: Array<string | number | boolean>;
    /** Native input name shared by the checkboxes. */
    name?: string;
}

export interface DatePickerCompoundProps
    extends ControlledCompoundProps, DisabledProps, AutoFocusProps, SemanticDOMProps {
    /** Custom suffix content. Prefer this to suffixIcon. */
    suffix?: React.ReactNode;
    /** Picker type. */
    picker?: "date" | "week" | "month" | "quarter" | "year";
    /** Display and parsing format. */
    format?: JSONValue;
    /** Additional picker footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Placeholder text. */
    placeholder?: JSONValue;
    /** Whether the picker may be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Whether the picker popup is initially open. */
    defaultOpen?: boolean;
    /** Named function reference returning the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Component-level picker locale configuration. */
    locale?: Record<string, JSONValue>;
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
    /** Whether the popup is open. */
    open?: boolean;
    /** Picker size. */
    size?: "small" | "medium" | "middle" | "large";
    /** Visual variant. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Validation status. */
    status?: "error" | "warning";
    /** Earliest selectable date. */
    minDate?: string;
    /** Latest selectable date. */
    maxDate?: string;
    /** Named disabled-date function. */
    disabledDate?: FunctionProps;
    /** Named disabled-time function. */
    disabledTime?: FunctionProps;
    /** Preset date or date-range definitions. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset date or date-range value, or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Whether to show time selection. */
    showTime?: boolean | Record<string, JSONValue>;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Whether a confirmation action is required. */
    needConfirm?: boolean;
    /** Content rendered before the date input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Named cell rendering function. */
    cellRender?: FunctionProps;
    /** Named panel rendering function. */
    panelRender?: FunctionProps;
    /** Named tag rendering function used by multiple selection. */
    tagRender?: FunctionProps;
    /** Named component factories for picker panels and footer buttons. */
    components?: PickerComponents;
}

export interface DateRangePickerProps extends DatePickerCompoundProps {
    /** Separator between range inputs. */
    separator?: React.ReactNode;
    /** Whether empty start/end values are allowed. */
    allowEmpty?: [boolean, boolean];
    /** Order values chronologically. */
    order?: boolean;
}

export interface FormErrorListProps extends CompoundProps {
    /** Field identifier. */
    fieldId?: string;
    /** Help content. */
    help?: React.ReactNode;
    /** Help validation status. */
    helpStatus?: "success" | "warning" | "error" | "validating";
    /** Error messages. */
    errors?: React.ReactNode[];
    /** Warning messages. */
    warnings?: React.ReactNode[];
    /** Current visibility. */
    visible?: boolean;
}

export interface FormProviderProps extends CompoundProps, ChildrenProps {
    /** Validation message templates. */
    validateMessages?: Record<string, JSONValue>;
    /** Last changed form name. */
    changedForm?: string;
    /** Last changed fields. */
    changedFields?: Array<Record<string, JSONValue>>;
    /** Last finished form name. */
    finishedForm?: string;
    /** Last finished values. */
    finishedValues?: Record<string, JSONValue>;
}

export interface TextAreaInputProps
    extends Omit<ControlledCompoundProps, "value">, DisabledProps, AutoFocusProps, SemanticDOMProps {
    /** Controlled value. */
    value?: string;
    /** Submit shortcut. Omit to report Enter without preventing its native newline. */
    submitOn?: "enter" | "ctrl+enter" | "mod+enter" | "none";
    /** Insert text at the caret or replace the selection. Change requestId to repeat a command. */
    insertText?:
        | string
        | {
              text: string;
              position?: "selection" | "start" | "end";
              focus?: boolean;
              requestId: string | number;
          };
    /** Set or read the selection as UTF-16 offsets. */
    selection?: { start: number; end: number };
    /** Report changes to selection to Dash. Disabled by default. */
    trackSelection?: boolean;
    /** Focus the textarea, optionally moving the caret. Change requestId to repeat the command. */
    focusRequest?: {
        requestId: string | number;
        cursor?: "start" | "end";
        preventScroll?: boolean;
    };
    /** Placeholder text. */
    placeholder?: string;
    /** Number of visible rows. */
    rows?: number;
    /** Auto-size configuration. */
    autoSize?: boolean | { minRows?: number; maxRows?: number };
    /** Whether the input may be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Initial uncontrolled value. */
    defaultValue?: string;
    /** Maximum character count. */
    maxLength?: number;
    /** Show character count. */
    showCount?: boolean | Record<string, JSONValue>;
    /** Character-count configuration. */
    count?: Record<string, JSONValue>;
    /** Whether the input is read-only. */
    readOnly?: boolean;
    /** Visual variant. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Validation status. */
    status?: "error" | "warning";
    /** Input size. */
    size?: "small" | "medium" | "middle" | "large";
}

export interface SearchInputProps
    extends Omit<ControlledCompoundProps, "value">, DisabledProps, AutoFocusProps, SemanticDOMProps {
    /** Controlled value. */
    value?: string;
    /** Placeholder text. */
    placeholder?: string;
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Search button content. `true` renders the default search button. */
    enterButton?: boolean | React.ReactNode;
    /** Search icon. */
    searchIcon?: React.ReactNode;
    /** Whether search is loading. */
    loading?: boolean;
    /** Whether the input may be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Browser autocomplete behavior. */
    autoComplete?: string;
    /** Character-count configuration. */
    count?: Record<string, JSONValue>;
    /** Initial uncontrolled value. */
    defaultValue?: string;
    /** Maximum character count. */
    maxLength?: number;
    /** Content rendered before the input. */
    prefix?: React.ReactNode;
    /** Content rendered after the input. */
    suffix?: React.ReactNode;
    /** Whether the input is read-only. */
    readOnly?: boolean;
    /** Whether to show the character count. */
    showCount?: boolean | Record<string, JSONValue>;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Last submitted search value. */
    searchValue?: string;
    /** Search trigger source. */
    searchSource?: "clear" | "input";
}

export interface PasswordInputProps
    extends CompoundProps, DisabledProps, AutoFocusProps, DebounceProps, SemanticDOMProps {
    /** Password value. Dash persistence is intentionally unavailable. */
    value?: string;
    /** Placeholder text. */
    placeholder?: string;
    /** Visibility-toggle configuration. */
    visibilityToggle?: boolean | Record<string, JSONValue>;
    /** Toggle action. */
    action?: "click" | "hover";
    /** Named icon rendering function. */
    iconRender?: FunctionProps;
    /** Current password visibility. */
    visible?: boolean;
    /** Whether the input may be cleared. */
    allowClear?: boolean | AccessibleAllowClearConfig;
    /** Character-count configuration. */
    count?: Record<string, JSONValue>;
    /** Initial uncontrolled value. */
    defaultValue?: string;
    /** Maximum character count. */
    maxLength?: number;
    /** Content rendered before the input. */
    prefix?: React.ReactNode;
    /** Content rendered after the input. */
    suffix?: React.ReactNode;
    /** Input size. */
    size?: "small" | "medium" | "middle" | "large";
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface OTPInputProps
    extends Omit<ControlledCompoundProps, "value">, DisabledProps, AutoFocusProps, SemanticDOMProps {
    /** Controlled value. */
    value?: string;
    /** Number of OTP cells. */
    length?: number;
    /** Mask configuration. */
    mask?: boolean | string;
    /** Separator node or named render function receiving the cell index. */
    separator?: React.ReactNode | FunctionProps;
    /** Named formatter. */
    formatter?: FunctionProps;
    /** HTML input type. */
    type?: string;
    /** Browser autocomplete hint. */
    autoComplete?: string;
    /** Current individual input values. */
    inputValues?: string[];
    /** Initial uncontrolled value. */
    defaultValue?: string;
    /** Input size. */
    size?: "small" | "medium" | "middle" | "large";
    /** Validation status. */
    status?: "error" | "warning";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}

export interface RadioGroupProps extends ControlledCompoundProps, ChildrenProps, DisabledProps, SemanticDOMProps {
    /** Radio option definitions. */
    options?: Array<string | number | Record<string, JSONValue>>;
    /** Option presentation. */
    optionType?: "default" | "button";
    /** Button style. */
    buttonStyle?: "outline" | "solid";
    /** Group size. */
    size?: "small" | "medium" | "middle" | "large";
    /** Native input name. */
    name?: string;
    /** Fill the available width. */
    block?: boolean;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Group direction. */
    orientation?: "horizontal" | "vertical";
    /** Whether options are arranged vertically. */
    vertical?: boolean;
}

export interface TimeRangePickerProps extends DateRangePickerProps {
    /** Use a 12-hour clock. */
    use12Hours?: boolean;
    /** Hour step. */
    hourStep?: number;
    /** Minute step. */
    minuteStep?: number;
    /** Second step. */
    secondStep?: number;
    /** Initial uncontrolled selected range. */
    defaultValue?: JSONValue;
    /** Initial values shown when the time panel opens. */
    defaultOpenValue?: JSONValue;
    /** Controlled panel range value. */
    pickerValue?: JSONValue;
    /** Preview value displayed while navigating the panel. */
    previewValue?: JSONValue;
    /** Preset time-range definitions. */
    presets?: Array<{
        /** Preset label. */
        label: React.ReactNode;
        /** Preset time-range value, or a named function that returns it. */
        value: JSONValue | FunctionProps;
    }>;
    /** Update selected times while scrolling columns. */
    changeOnScroll?: boolean;
    /** Hide disabled time options. */
    hideDisabledOptions?: boolean;
    /** Disable direct text entry. */
    inputReadOnly?: boolean;
    /** Content rendered before the time input. */
    prefix?: React.ReactNode;
    /** Custom suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Additional panel footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
}

export interface TableSummaryProps extends CompoundProps, ChildrenProps {
    /** Fix the summary to the top or bottom of the table. */
    fixed?: boolean | "top" | "bottom";
}
export interface TableSummaryRowProps extends CompoundProps, ChildrenProps {}
export interface TableSummaryCellProps extends CompoundProps, ChildrenProps {
    /** Column index occupied by this summary cell. */
    index?: number;
    /** Number of columns spanned by the cell. */
    colSpan?: number;
    /** Number of rows spanned by the cell. */
    rowSpan?: number;
    /** Cell text alignment. */
    align?: "left" | "right" | "center";
}
