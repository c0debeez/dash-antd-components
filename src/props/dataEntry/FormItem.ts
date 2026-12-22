/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ChildrenProps, FunctionProps } from "props/shared/common";
import { AntdComponentProps, JSONValue } from "props/shared/antd";

export interface FormItemProps extends AntdComponentProps, ChildrenProps {
    /** Field name or nested name path. */
    name?: string | number | Array<string | number>;
    /** Field label. */
    label?: React.ReactNode;
    /** Validation rule definitions. */
    rules?: any[];
    /** Whether the field is required. */
    required?: boolean;
    /** Validation help content. */
    help?: React.ReactNode;
    /** Validation status. */
    validateStatus?: "success" | "warning" | "error" | "validating";
    /** Display feedback icon. */
    hasFeedback?: boolean | { icons?: any };
    /** Dependent field name paths. */
    dependencies?: Array<string | Array<string | number>>;
    /** Initial value for this field. */
    initialValue?: JSONValue;
    /** Child prop receiving the field value. */
    valuePropName?: string;
    /** Skip Form.Item layout wrapper. */
    noStyle?: boolean;
    /** Keep field hidden while participating in validation. */
    hidden?: boolean;
    /** Preserve value when unmounted. */
    preserve?: boolean;
    /** Tooltip for field label. */
    tooltip?: React.ReactNode | any;
    /** Label column layout for this form item. */
    labelCol?: any;
    /** Control column layout for this form item. */
    wrapperCol?: any;
    /** Additional content displayed below the control. */
    extra?: React.ReactNode;
    /** Variables available to validation message templates. */
    messageVariables?: Record<string, unknown>;
    /** Named function reference used to normalize field values. */
    normalize?: any;
    /** Whether labels display a trailing colon. */
    colon?: boolean;
    /** Named function used to derive a value from the child change event. */
    getValueFromEvent?: FunctionProps;
    /** Named function used to map a field value to child props. */
    getValueProps?: FunctionProps;
    /** Native label target id. */
    htmlFor?: string;
    /** Alignment of this form item's label. */
    labelAlign?: "start" | "end" | "left" | "right";
    /** Layout override for this form item. */
    layout?: "horizontal" | "vertical";
    /** Whether or when the item rerenders after form updates. */
    shouldUpdate?: boolean | any;
    /** Child event name used to collect the field value. */
    trigger?: string;
    /** Delay in milliseconds before validation starts. */
    validateDebounce?: number;
    /** Whether validation stops at the first failure or runs in parallel. */
    validateFirst?: boolean | "parallel";
    /** Event names that trigger validation for this field. */
    validateTrigger?: string | string[];
}
