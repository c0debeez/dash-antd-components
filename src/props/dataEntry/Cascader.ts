import React from "react";
import {
    AllowClearConfig,
    AutoFocusProps,
    ChildrenProps,
    DashNode,
    DisabledProps,
    FunctionProps,
    SemanticDOMProps,
} from "props/shared/common";
import { DebounceProps } from "props/shared/dash";
import { AntdComponentProps, ControlledValueProps, JSONValue, OpenStateProps, OptionsProps } from "props/shared/antd";

export interface CascaderProps
    extends
        AntdComponentProps,
        ChildrenProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OpenStateProps,
        OptionsProps,
        SemanticDOMProps {
    /** Placeholder text. */
    placeholder?: string;
    /** Initial selected path or paths. */
    defaultValue?: JSONValue;
    /** Whether the current selection may be cleared, or its clear-icon configuration. */
    allowClear?: boolean | AllowClearConfig;
    /** Select parents and children independently in multiple mode. */
    checkStrictly?: boolean;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether the popup is initially open. */
    defaultOpen?: boolean;
    /** Whether multiple selection is enabled. */
    multiple?: boolean;
    /** Search configuration. Named function references are supported for filter, render, and sort. */
    showSearch?:
        | boolean
        | {
              autoClearSearchValue?: boolean;
              filter?: FunctionProps;
              limit?: number | false;
              matchInputWidth?: boolean;
              render?: FunctionProps;
              searchIcon?: React.ReactNode;
              searchValue?: string;
              sort?: FunctionProps;
          };
    /** Whether selecting an intermediate option immediately updates the value. */
    changeOnSelect?: boolean;
    /** Named function reference used to render the selected path. */
    displayRender?: FunctionProps;
    /** Named function reference used to render selected tags in multiple mode. */
    tagRender?: FunctionProps;
    /** Named function reference used to render the popup content. */
    popupRender?: FunctionProps;
    /** Action that expands a submenu. */
    expandTrigger?: "click" | "hover";
    /** Mapping between custom option fields and Cascader fields. */
    fieldNames?: { label?: string; value?: string; children?: string };
    /** Enable Dash async-load events, or provide a named browser loader for synchronous Ant Design integration. */
    loadData?: boolean | FunctionProps;
    /** Named function reference that returns the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Custom submenu expansion icon. */
    expandIcon?: React.ReactNode;
    /** Custom lazy-loading icon. */
    loadingIcon?: React.ReactNode;
    /** Maximum number of selected tags to display. */
    maxTagCount?: number | "responsive";
    /** Content or named function rendered for omitted selected tags. */
    maxTagPlaceholder?: React.ReactNode | FunctionProps;
    /** Maximum displayed text length for each selected tag. */
    maxTagTextLength?: number;
    /** Content displayed when no options match. */
    notFoundContent?: React.ReactNode;
    /** Popup placement. */
    placement?: "bottomLeft" | "bottomRight" | "topLeft" | "topRight";
    /** Custom selector prefix. */
    prefix?: React.ReactNode;
    /** Custom selector suffix icon. */
    suffixIcon?: React.ReactNode;
    /** Custom multiple-selection remove icon. */
    removeIcon?: React.ReactNode;
    /** Strategy used to display checked tree nodes. */
    showCheckedStrategy?: "SHOW_PARENT" | "SHOW_CHILD";
    /** Named function reference used to render popup options. */
    optionRender?: FunctionProps;
    /** Selected option paths emitted after a value change. Multiple mode returns one option-object array per path. */
    selectedOptions?: Array<Record<string, JSONValue>> | Array<Array<Record<string, JSONValue>>>;
    /** Current search text emitted by the search input (read-only Dash output). */
    searchValue?: string;
    /** Option path that most recently requested asynchronous children. */
    loadedOptions?: Array<Record<string, JSONValue>>;
    /** Validation status. */
    status?: "error" | "warning";
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Input appearance variant. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
}
