/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import {
    AllowClearConfig,
    AutoFocusProps,
    DashNode,
    DisabledProps,
    FunctionProps,
    SemanticDOMProps,
} from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, JSONValue, OpenStateProps, OptionsProps } from "props/shared/antd";

export interface SelectProps
    extends
        AntdComponentProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OpenStateProps,
        OptionsProps,
        SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: React.ReactNode;
    /** Select mode. */
    mode?: "multiple" | "tags";
    /** Whether to allow clearing. */
    allowClear?: boolean | AllowClearConfig;
    /** Browser autocomplete behavior for the search input. */
    autoComplete?: string;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether search is enabled. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              defaultOpen?: boolean;
              filterOption?: boolean | FunctionProps;
              filterSort?: FunctionProps;
              optionFilterProp?: string | string[];
              searchValue?: string;
              searchIcon?: React.ReactNode;
          };
    /** Whether value is returned as an object containing value and label. */
    labelInValue?: boolean;
    /** Which option field is used as the selected display label. Defaults to label. */
    optionLabelProp?: string;
    /** Maximum selected tag count. */
    maxTagCount?: number | "responsive";
    /** Whether the first matching option is active by default. */
    defaultActiveFirstOption?: boolean;
    /** Initial uncontrolled popup visibility. */
    defaultOpen?: boolean;
    /** Initial uncontrolled selected value. */
    defaultValue?: JSONValue;
    /** Mapping between custom option field names and Select fields. */
    fieldNames?: Record<string, string>;
    /** Named function returning the popup container. */
    getPopupContainer?: FunctionProps;
    /** Whether to display a loading indicator. */
    loading?: boolean;
    /** Height of the virtualized option list. */
    listHeight?: number;
    /** Custom loading icon. */
    loadingIcon?: React.ReactNode;
    /** Maximum number of values that can be selected. */
    maxCount?: number;
    /** Content rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode;
    /** Maximum text length for each displayed tag. */
    maxTagTextLength?: number;
    /** Icon displayed beside selected menu items. */
    menuItemSelectedIcon?: React.ReactNode;
    /** Content displayed when no options are available. */
    notFoundContent?: React.ReactNode;
    /** Named function reference used to render dropdown options. */
    optionRender?: any;
    /** Named function reference used to render the selected label. */
    labelRender?: FunctionProps;
    /** Named function reference used to render popup content. */
    popupRender?: any;
    /** Whether the popup matches the select width, or its fixed width. */
    popupMatchSelectWidth?: boolean | number;
    /** Content displayed before the selection. */
    prefix?: React.ReactNode;
    /** Custom remove icon in multiple or tags mode. */
    removeIcon?: React.ReactNode;
    /** Current search text emitted by the search input (read-only Dash output). */
    searchValue?: string;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Select size. */
    size?: "small" | "medium" | "large";
    /** Validation status. */
    status?: "error" | "warning";
    /** Custom dropdown arrow icon. */
    suffixIcon?: React.ReactNode;
    /** Named function reference used to render selected tags. */
    tagRender?: any;
    /** Characters that split typed text into tags. */
    tokenSeparators?: string[] | FunctionProps;
    /** Select appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Most recently selected option. */
    selectedOption?: Record<string, JSONValue>;
    /** Most recently selected value. */
    selectedValue?: JSONValue;
}
