/* eslint-disable @typescript-eslint/no-explicit-any, @typescript-eslint/no-empty-object-type */
import React from "react";
import { CommonProps } from "props/common";
import { DashBaseProps, DebounceProps, PersistenceProps } from "props/dash";

export type JSONValue = any;

export interface FunctionReference {
    /** Name registered below window.dashAntdFunctions. */
    function: string;
    /** Extra JSON-safe options passed to the named function. */
    options?: Record<string, JSONValue>;
}

export interface CompoundProps extends DashBaseProps, CommonProps {
    /** Component content. */
    children?: React.ReactNode;
    /** Root title or component title content. */
    title?: React.ReactNode;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, JSONValue> | FunctionReference;
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, JSONValue> | FunctionReference;
    /** Whether the component is disabled. */
    disabled?: boolean;
}

export interface ControlledCompoundProps extends CompoundProps, PersistenceProps, DebounceProps {
    /** Controlled value. */
    value?: JSONValue;
    /** Number of value changes. */
    n_changes?: number;
}

export interface SpaceAddonProps extends CompoundProps {
    /** Visual variant inherited by the compact control. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Validation status inherited by the compact control. */
    status?: "error" | "warning";
}

export interface CascaderPanelProps extends ControlledCompoundProps {
    /** Cascader options. */
    options?: JSONValue[];
    /** Whether multiple values may be selected. */
    multiple?: boolean;
    /** Expand trigger. */
    expandTrigger?: "click" | "hover";
    /** Field-name mapping. */
    fieldNames?: Record<string, string>;
    /** Named function used to lazily load options. */
    loadData?: FunctionReference;
    /** Named option rendering function. */
    optionRender?: FunctionReference;
    /** Selected options emitted after a change. */
    selectedOptions?: Array<Record<string, JSONValue>>;
}

export interface CheckboxGroupProps extends ControlledCompoundProps {
    /** Checkbox option definitions. */
    options?: Array<string | number | Record<string, JSONValue>>;
    /** Native input name shared by the checkboxes. */
    name?: string;
}

export interface DatePickerCompoundProps extends ControlledCompoundProps {
    /** Display and parsing format. */
    format?: string | FunctionReference;
    /** Placeholder text. */
    placeholder?: JSONValue;
    /** Whether the picker may be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
    /** Whether the popup is open. */
    open?: boolean;
    /** Picker size. */
    size?: "small" | "middle" | "large";
    /** Visual variant. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Validation status. */
    status?: "error" | "warning";
    /** Earliest selectable date. */
    minDate?: string;
    /** Latest selectable date. */
    maxDate?: string;
    /** Named disabled-date function. */
    disabledDate?: FunctionReference;
    /** Named disabled-time function. */
    disabledTime?: FunctionReference;
    /** Preset date definitions. */
    presets?: Array<Record<string, JSONValue>>;
    /** Whether to show time selection. */
    showTime?: boolean | Record<string, JSONValue>;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Whether a confirmation action is required. */
    needConfirm?: boolean;
    /** Number of popup open-state changes. */
    n_open_changes?: number;
}

export interface DateRangePickerProps extends DatePickerCompoundProps {
    /** Separator between range inputs. */
    separator?: React.ReactNode;
    /** Whether empty start/end values are allowed. */
    allowEmpty?: [boolean, boolean];
    /** Order values chronologically. */
    order?: boolean;
}
export interface MonthPickerProps extends DatePickerCompoundProps {}
export interface WeekPickerProps extends DatePickerCompoundProps {}
export interface QuarterPickerProps extends DatePickerCompoundProps {}
export interface YearPickerProps extends DatePickerCompoundProps {}

export interface FormListProps extends CompoundProps {
    /** Form field path. */
    name: string | number | Array<string | number>;
    /** Initial list value. */
    initialValue?: JSONValue[];
    /** Validation rules. */
    rules?: Array<Record<string, JSONValue>>;
    /** Named render function receiving fields, operations and metadata. */
    render: FunctionReference;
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
    /** Number of visibility changes. */
    n_visible_changes?: number;
}

export interface FormProviderProps extends CompoundProps {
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
    /** Number of form change events. */
    n_form_changes?: number;
    /** Number of form finish events. */
    n_form_finishes?: number;
}

export interface InputTextAreaProps extends ControlledCompoundProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Number of visible rows. */
    rows?: number;
    /** Auto-size configuration. */
    autoSize?: boolean | Record<string, number>;
    /** Maximum character count. */
    maxLength?: number;
    /** Show character count. */
    showCount?: boolean | Record<string, JSONValue>;
    /** Whether the input is read-only. */
    readOnly?: boolean;
    /** Visual variant. */
    variant?: "outlined" | "filled" | "borderless" | "underlined";
    /** Validation status. */
    status?: "error" | "warning";
}

export interface InputSearchProps extends ControlledCompoundProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Search button content. */
    enterButton?: boolean | React.ReactNode;
    /** Search icon. */
    searchIcon?: React.ReactNode;
    /** Whether search is loading. */
    loading?: boolean;
    /** Whether the input may be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
    /** Last submitted search value. */
    searchValue?: string;
    /** Search trigger source. */
    searchSource?: "clear" | "input";
    /** Number of search actions. */
    n_searches?: number;
}

export interface InputPasswordProps extends ControlledCompoundProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Visibility-toggle configuration. */
    visibilityToggle?: boolean | Record<string, JSONValue>;
    /** Toggle action. */
    action?: "click" | "hover";
    /** Named icon rendering function. */
    iconRender?: FunctionReference;
    /** Current password visibility. */
    visible?: boolean;
    /** Number of visibility changes. */
    n_visible_changes?: number;
}

export interface InputOTPProps extends ControlledCompoundProps {
    /** Number of OTP cells. */
    length?: number;
    /** Mask configuration. */
    mask?: boolean | string;
    /** Separator node or named renderer. */
    separator?: React.ReactNode | FunctionReference;
    /** Named formatter. */
    formatter?: FunctionReference;
    /** HTML input type. */
    type?: string;
    /** Browser autocomplete hint. */
    autoComplete?: string;
    /** Current individual input values. */
    inputValues?: string[];
}

export interface MentionsOptionProps extends CompoundProps {
    /** Mention value. */
    value: string;
}

export interface RadioGroupProps extends ControlledCompoundProps {
    /** Radio option definitions. */
    options?: Array<string | number | Record<string, JSONValue>>;
    /** Option presentation. */
    optionType?: "default" | "button";
    /** Button style. */
    buttonStyle?: "outline" | "solid";
    /** Group size. */
    size?: "small" | "middle" | "large";
    /** Native input name. */
    name?: string;
    /** Fill the available width. */
    block?: boolean;
}

export interface RadioButtonProps extends CompoundProps {
    /** Radio value. */
    value?: JSONValue;
    /** Whether the radio is checked. */
    checked?: boolean;
    /** Number of changes. */
    n_changes?: number;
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
}

export interface UploadDraggerProps extends CompoundProps {
    /** Upload endpoint. */
    action?: string | FunctionReference;
    /** Accepted file types. */
    accept?: string;
    /** Current files. */
    fileList?: Array<Record<string, JSONValue>>;
    /** Allow multiple files. */
    multiple?: boolean;
    /** Maximum file count. */
    maxCount?: number;
    /** Request method. */
    method?: "POST" | "PUT" | "PATCH" | "post" | "put" | "patch";
    /** Request headers. */
    headers?: Record<string, string>;
    /** Named pre-upload hook. */
    beforeUpload?: FunctionReference;
    /** Named custom request function. */
    customRequest?: FunctionReference;
    /** Number of file-list changes. */
    n_changes?: number;
    /** Number of drop events. */
    n_drops?: number;
}

export interface MenuItemProps extends CompoundProps {
    /** Menu item key. */
    eventKey?: string;
    /** Menu item icon. */
    icon?: React.ReactNode;
    /** Extra trailing content. */
    extra?: React.ReactNode;
    /** Whether the item is dangerous. */
    danger?: boolean;
}
export interface SubMenuProps extends MenuItemProps {
    /** Submenu title. */ title?: React.ReactNode;
}
export interface MenuDividerProps extends CompoundProps {
    /** Render as a dashed line. */ dashed?: boolean;
}
export interface MenuItemGroupProps extends CompoundProps {
    /** Group title. */ title?: React.ReactNode;
}
export interface TabPaneProps extends CompoundProps {
    /** Tab header content. */
    tab?: React.ReactNode;
    /** Force rendering of the tab content when it is inactive. */
    forceRender?: boolean;
    /** Whether the tab can be closed. */
    closable?: boolean;
    /** Custom close icon. */
    closeIcon?: React.ReactNode;
}
export interface CollapsePanelProps extends CompoundProps {
    /** Panel header content. */
    header?: React.ReactNode;
    /** Extra content rendered at the end of the header. */
    extra?: React.ReactNode;
    /** Whether to display the expand arrow. */
    showArrow?: boolean;
    /** Area that can toggle the panel, or disabled state. */
    collapsible?: "header" | "icon" | "disabled";
    /** Force rendering of panel content while collapsed. */
    forceRender?: boolean;
}
export interface TableColumnProps extends CompoundProps {
    /** Column header content. */
    title?: React.ReactNode;
    /** Record field path used by the column. */
    dataIndex?: string | string[];
    /** Column width. */
    width?: number | string;
    /** Cell text alignment. */
    align?: "left" | "right" | "center";
    /** Fix the column to the left or right edge. */
    fixed?: boolean | "left" | "right";
    /** Named browser function used to render cell content. */
    render?: FunctionReference;
    /** Enable default sorting or provide a named comparator function. */
    sorter?: boolean | FunctionReference;
    /** Available filter menu entries. */
    filters?: Array<Record<string, JSONValue>>;
}
export interface TableColumnGroupProps extends CompoundProps {
    /** Column-group header content. */
    title?: React.ReactNode;
}
export interface TableSummaryProps extends CompoundProps {
    /** Fix the summary to the top or bottom of the table. */
    fixed?: boolean | "top" | "bottom";
}
export interface TableSummaryRowProps extends CompoundProps {}
export interface TableSummaryCellProps extends CompoundProps {
    /** Column index occupied by this summary cell. */
    index?: number;
    /** Number of columns spanned by the cell. */
    colSpan?: number;
    /** Number of rows spanned by the cell. */
    rowSpan?: number;
    /** Cell text alignment. */
    align?: "left" | "right" | "center";
}
export interface TimelineItemProps extends CompoundProps {
    /** Timeline marker color. */
    color?: string;
    /** Side on which the item is placed. */
    placement?: "start" | "end";
    /** Whether to display a loading marker. */
    loading?: boolean;
    /** Custom timeline marker icon. */
    icon?: React.ReactNode;
    /** Timeline item content. */
    content?: React.ReactNode;
}
export interface TreeNodeProps extends CompoundProps {
    /** Internal event key forwarded to Ant Design. */
    eventKey?: string | number;
    /** Stable Dash-friendly node key. */
    nodeKey?: string | number;
    /** Whether the node can be checked. */
    checkable?: boolean;
    /** Whether the node can be selected. */
    selectable?: boolean;
    /** Custom node icon. */
    icon?: React.ReactNode;
    /** Whether the node is a leaf. */
    isLeaf?: boolean;
}
export interface TreeSelectNodeProps extends TreeNodeProps {
    /** Value represented by the tree-select node. */
    value?: JSONValue;
}

export interface GridBreakpointProps extends DashBaseProps {
    /** Whether to refresh values when breakpoints change. */
    refreshOnChange?: boolean;
    /** Current responsive screens. */
    screens?: Record<string, boolean>;
    /** Active breakpoint names. */
    activeBreakpoints?: string[];
    /** Number of responsive-state changes. */
    n_changes?: number;
}

export interface ThemeTokenProps extends DashBaseProps {
    /** Current JSON-safe Ant Design design token. */
    token?: Record<string, JSONValue>;
    /** Current CSS-in-JS hash identifier. */
    hashId?: string;
    /** Number of token changes. */
    n_changes?: number;
}

export interface ConfigConsumerProps extends DashBaseProps {
    /** Current component size. */
    componentSize?: "small" | "middle" | "large";
    /** Current disabled state. */
    componentDisabled?: boolean;
    /** Number of configuration changes. */
    n_changes?: number;
}
