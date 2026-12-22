/* eslint-disable @typescript-eslint/no-explicit-any */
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
import { AntdComponentProps, ControlledValueProps, OptionsProps } from "props/shared/antd";

export interface AutoCompleteProps
    extends
        AntdComponentProps,
        ChildrenProps,
        ControlledValueProps,
        DisabledProps,
        AutoFocusProps,
        DebounceProps,
        OptionsProps,
        SemanticDOMProps {
    /** Current input value. */
    value?: string;
    /** Placeholder text. */
    placeholder?: React.ReactNode;
    /** Whether the dropdown is open. */
    open?: boolean;
    /**
     * Whether the popup matches the input width, or the fixed popup width.
     * Setting this to false also disables virtual scrolling.
     */
    popupMatchSelectWidth?: boolean | number;
    /** Initial value used when the component is uncontrolled. */
    defaultValue?: string;
    /** Whether the first option is automatically active. */
    defaultActiveFirstOption?: boolean;
    /**
     * Search configuration. `filterOption` accepts a boolean or a named Dash
     * function reference; search events update `searchValue`.
     */
    showSearch?:
        | true
        | {
              filterOption?: any;
          };
    /** Whether the input may be cleared. */
    allowClear?: boolean | AllowClearConfig;
    /** Custom suffix content or a named state-based render function. */
    suffix?: DashNode | FunctionProps;
    /** Whether keyboard selection backfills the input value. */
    backfill?: boolean;
    /** Initial open state of the suggestion popup. */
    defaultOpen?: boolean;
    /** Named Dash function reference used to render popup content. */
    popupRender?: FunctionProps;
    /** Named Dash function reference that returns the popup container element. */
    getPopupContainer?: FunctionProps;
    /** Text shown while no options match. */
    notFoundContent?: React.ReactNode;
    /** Input status. */
    status?: "error" | "warning";
    /** Input size. */
    size?: "small" | "medium" | "large";
    /** Variant of the input. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Whether virtual scrolling is enabled. */
    virtual?: boolean;
    /** Current search text, updated whenever the user types in the input. */
    searchValue?: string;
    /** Value of the most recently selected option. */
    selectedValue?: string;
}
