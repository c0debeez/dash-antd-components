import React from "react";
import { AutoFocusProps, DisabledProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { AntdComponentProps } from "props/shared/antd";

export interface SwitchProps
    extends AntdComponentProps, DisabledProps, AutoFocusProps, PersistenceProps, SemanticDOMProps {
    /** Whether the switch is checked. */
    checked?: boolean;
    /** Checked content. */
    checkedChildren?: React.ReactNode;
    /** Unchecked content. */
    unCheckedChildren?: React.ReactNode;
    /** Whether loading state is active. */
    loading?: boolean;
    /** Initial uncontrolled checked state. */
    defaultChecked?: boolean;
    /** Initial uncontrolled value alias. */
    defaultValue?: boolean;
    /** Switch size. */
    size?: "small" | "medium";
    /** Alias for the controlled checked state. */
    value?: boolean;
    /** Checked state emitted by the latest click event. */
    clickedChecked?: boolean;
    /** Number of click events. */
    n_clicks?: number;
    /** Number of blur events. */
    n_blur?: number;
}
