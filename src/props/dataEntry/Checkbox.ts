import { AutoFocusProps, ChildrenProps, DisabledProps, FunctionProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { AntdComponentProps, JSONValue } from "props/shared/antd";

export interface CheckboxProps
    extends AntdComponentProps, ChildrenProps, DisabledProps, AutoFocusProps, PersistenceProps {
    /** Whether the checkbox is checked. */
    checked?: boolean;
    /** Initial checked state when the component is uncontrolled. */
    defaultChecked?: boolean;
    /** Whether the checkbox is indeterminate. */
    indeterminate?: boolean;
    /** Semantic DOM class names or a named function reference. */
    classNames?: Record<string, JSONValue> | FunctionProps;
    /** Semantic DOM styles or a named function reference. */
    styles?: Record<string, JSONValue> | FunctionProps;
    /** Option identity used when the checkbox is nested in CheckboxGroup. */
    value?: string | number | boolean;
    /** Native input name. */
    name?: string;
    /** Native title text. */
    title?: string;
    /** Whether the native checkbox is required. */
    required?: boolean;
    /** An integer that represents the number of times this component lost focus. */
    n_blur?: number;
}
