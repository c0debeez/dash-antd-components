/* eslint-disable @typescript-eslint/no-explicit-any, @typescript-eslint/no-empty-object-type */
import React from "react";
import { CommonProps, DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";

export type { FunctionProps } from "props/shared/common";
import { DashBaseProps, DebounceProps, PersistenceProps } from "props/shared/dash";

export type JSONValue = any;

export interface CompoundProps extends DashBaseProps, CommonProps {
    /** Component content. */
    children?: React.ReactNode;
    /** Root title or component title content. */
    title?: React.ReactNode;
    /** Whether the component is disabled. */
    disabled?: boolean;
}

export interface ControlledCompoundProps extends CompoundProps, PersistenceProps, DebounceProps {
    /** Controlled value. */
    value?: JSONValue;
}

export interface AddonSpaceProps extends DashBaseProps, CommonProps {
    /** Custom content rendered as a compact-layout cell. */
    children?: React.ReactNode;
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
    /** Enable Dash async-load events, or provide a named browser loader. */
    loadData?: boolean | FunctionProps;
    /** Named option rendering function. */
    optionRender?: FunctionProps;
    /** Selected option paths emitted after a change. Multiple mode returns one option-object array per path. */
    selectedOptions?: Array<Record<string, JSONValue>> | Array<Array<Record<string, JSONValue>>>;
}

export interface CheckboxGroupProps extends ControlledCompoundProps {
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

export interface DatePickerCompoundProps extends ControlledCompoundProps, SemanticDOMProps {
    /** Picker type. */
    picker?: "date" | "week" | "month" | "quarter" | "year";
    /** Display and parsing format. */
    format?: JSONValue;
    /** Additional picker footer content or a named render function reference. */
    renderExtraFooter?: DashNode | FunctionProps;
    /** Placeholder text. */
    placeholder?: JSONValue;
    /** Whether the picker may be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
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
    /** Panel component overrides. */
    components?: Record<string, JSONValue>;
}

export interface DateRangePickerProps extends DatePickerCompoundProps {
    /** Separator between range inputs. */
    separator?: React.ReactNode;
    /** Whether empty start/end values are allowed. */
    allowEmpty?: [boolean, boolean];
    /** Order values chronologically. */
    order?: boolean;
}

export interface FormListProps extends CompoundProps {
    /** Form field path. */
    name: string | number | Array<string | number>;
    /** Initial list value. */
    initialValue?: JSONValue[];
    /** Validation rules. */
    rules?: Array<Record<string, JSONValue>>;
    /** Named render function receiving fields, operations and metadata. */
    render: FunctionProps;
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
}

export interface TextAreaInputProps extends ControlledCompoundProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Number of visible rows. */
    rows?: number;
    /** Auto-size configuration. */
    autoSize?: boolean | { minRows?: number; maxRows?: number };
    /** Whether the input may be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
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

export interface SearchInputProps extends ControlledCompoundProps, SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Search button content. `true` renders the default search button. */
    enterButton?: any;
    /** Search icon. */
    searchIcon?: React.ReactNode;
    /** Whether search is loading. */
    loading?: boolean;
    /** Whether the input may be cleared. */
    allowClear?: boolean | Record<string, JSONValue>;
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

export interface PasswordInputProps extends ControlledCompoundProps, SemanticDOMProps {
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
    allowClear?: boolean | Record<string, JSONValue>;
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

export interface OTPInputProps extends ControlledCompoundProps, SemanticDOMProps {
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

export interface RadioGroupProps extends ControlledCompoundProps {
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

export interface RadioButtonProps extends CompoundProps {
    /** Radio value. */
    value?: JSONValue;
    /** Whether the radio is checked. */
    checked?: boolean;
    /** Initial uncontrolled checked state. */
    defaultChecked?: boolean;
    /** Native radio input name. */
    name?: string;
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

export interface UploadDraggerProps extends CompoundProps, PersistenceProps, SemanticDOMProps {
    /** Upload endpoint. */
    action?: string | FunctionProps;
    /** Accepted file types. */
    accept?: string | { format?: string; filter?: string };
    /** Current files. */
    fileList?: Array<Record<string, JSONValue>>;
    /** Initial uncontrolled files. */
    defaultFileList?: Array<Record<string, JSONValue>>;
    /** Allow multiple files. */
    multiple?: boolean;
    /** Upload field name. */
    name?: string;
    /** Whether directory selection is enabled. */
    directory?: boolean;
    /** Upload list presentation. */
    listType?: "text" | "picture" | "picture-card" | "picture-circle";
    /** Maximum file count. */
    maxCount?: number;
    /** Request method. */
    method?: "POST" | "PUT" | "PATCH" | "post" | "put" | "patch";
    /** Request headers. */
    headers?: Record<string, string>;
    /** Named pre-upload hook. Runtime functions are accepted for wrapper integrations. */
    beforeUpload?: FunctionProps | ((file: unknown, fileList: unknown[]) => unknown);
    /** Named custom request function. */
    customRequest?: FunctionProps;
    /** Additional request data or named function. */
    data?: Record<string, JSONValue> | FunctionProps;
    /** Whether the upload list is displayed, or its icon configuration. */
    showUploadList?: boolean | Record<string, JSONValue>;
    /** Upload progress configuration. */
    progress?: Record<string, JSONValue>;
    /** Named function used to generate a local preview. */
    previewFile?: FunctionProps;
    /** Whether files can be pasted from the clipboard. */
    pastable?: boolean;
    /** Whether clicking opens the file dialog. */
    openFileDialogOnClick?: boolean;
    /** Whether requests include credentials. */
    withCredentials?: boolean;
    /** File emitted by the latest change event. */
    changedFile?: Record<string, JSONValue>;
    /** JSON-safe details from the latest change event. */
    changeEvent?: Record<string, JSONValue>;
    /** File emitted by the latest preview event. */
    previewedFile?: Record<string, JSONValue>;
    /** File emitted by the latest download event. */
    downloadFile?: Record<string, JSONValue>;
    /** File emitted by the latest remove event. */
    removedFile?: Record<string, JSONValue>;
    /** Files emitted by the latest drop event. */
    dropFiles?: Array<Record<string, JSONValue>>;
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
    /** Icon rendered before the tab label. */
    icon?: React.ReactNode;
    /** Force rendering of the tab content when it is inactive. */
    forceRender?: boolean;
    /** Destroy the tab content when it becomes inactive. */
    destroyOnHidden?: boolean;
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
export interface TableColumnProps extends Omit<CompoundProps, "title"> {
    /** Column header content. */
    title?: React.ReactNode | FunctionProps;
    /** Record field path used by the column. */
    dataIndex?: string | string[];
    /** Number of header columns spanned by this column. */
    colSpan?: number;
    /** Column width. */
    width?: number | string;
    /** Minimum column width when tableLayout is auto. */
    minWidth?: number;
    /** Cell text alignment. */
    align?: "left" | "right" | "center";
    /** Fix the column to the left or right edge. */
    fixed?: boolean | "start" | "end";
    /** Whether this column is hidden. */
    hidden?: boolean;
    /** Truncate overflowing cell content. */
    ellipsis?: boolean | { showTitle?: boolean };
    /** Responsive breakpoints at which this column is displayed. */
    responsive?: Array<"xs" | "sm" | "md" | "lg" | "xl" | "xxl">;
    /** Scope attribute applied to cells in this column. */
    rowScope?: "row" | "rowgroup";
    /** Named browser function used to render cell content. */
    render?: FunctionProps;
    /** Enable default sorting or provide a named comparator function. */
    sorter?: boolean | FunctionProps | { compare?: FunctionProps; multiple?: number };
    /** Initial sort order. */
    defaultSortOrder?: "ascend" | "descend";
    /** Controlled sort order. */
    sortOrder?: "ascend" | "descend" | null;
    /** Supported sort directions. */
    sortDirections?: Array<"ascend" | "descend">;
    /** Named render function for the custom sort icon. */
    sortIcon?: FunctionProps;
    /** Whether to show the next-sort tooltip, or its Tooltip configuration. */
    showSorterTooltip?: boolean | Record<string, JSONValue>;
    /** Available filter menu entries. */
    filters?: Array<Record<string, JSONValue>>;
    /** Initial filter values. */
    defaultFilteredValue?: JSONValue[];
    /** Controlled filter values. */
    filteredValue?: JSONValue[];
    /** Whether the filter icon is highlighted. */
    filtered?: boolean;
    /** Restore defaultFilteredValue when resetting filters. */
    filterResetToDefaultFilteredValue?: boolean;
    /** Trigger filtering when the filter menu closes. */
    filterOnClose?: boolean;
    /** Whether multiple filter values may be selected. */
    filterMultiple?: boolean;
    /** Filter menu presentation. */
    filterMode?: "menu" | "tree";
    /** Enable filter search or provide a named predicate. */
    filterSearch?: boolean | FunctionProps;
    /** Custom filter dropdown content or named render function. */
    filterDropdown?: React.ReactNode | FunctionProps;
    /** Additional Dropdown props for the filter popup. */
    filterDropdownProps?: Record<string, JSONValue>;
    /** Custom filter icon or named render function. */
    filterIcon?: React.ReactNode | FunctionProps;
    /** Named predicate that determines whether a record matches a filter. */
    onFilter?: FunctionProps;
    /** Named function returning attributes for a body cell. */
    onCell?: FunctionProps;
    /** Named function returning attributes for a header cell. */
    onHeaderCell?: FunctionProps;
    /** Named predicate controlling whether a cell should rerender. */
    shouldCellUpdate?: FunctionProps;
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
export interface TimelineItemProps extends CompoundProps, SemanticDOMProps {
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
    /** Whether the node checkbox is disabled. */
    disableCheckbox?: boolean;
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
    /** Whether the node checkbox is disabled. */
    disableCheckbox?: boolean;
}

export interface GridBreakpointProps extends DashBaseProps {
    /** Whether to refresh values when breakpoints change. */
    refreshOnChange?: boolean;
    /** Current responsive screens. */
    screens?: Record<string, boolean>;
    /** Active breakpoint names. */
    activeBreakpoints?: string[];
}

export interface ThemeTokenProps extends DashBaseProps {
    /** Token names to expose to Dash. Unknown names are ignored. When omitted, all JSON-safe tokens are returned. */
    tokenKeys?: string[];
    /** Current JSON-safe Ant Design design token. */
    token?: Record<string, JSONValue>;
    /** Current CSS-in-JS hash identifier. */
    hashId?: string;
}
