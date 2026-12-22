/* eslint-disable @typescript-eslint/no-explicit-any */
import React from "react";
import { ChildrenProps, DisabledProps, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { AntdComponentProps, JSONValue, Size } from "props/shared/antd";

export interface FormProps extends AntdComponentProps, ChildrenProps, DisabledProps, SemanticDOMProps {
    /** Number of successful form submissions. */
    n_submit?: number;
    /** Number of failed form submissions. */
    n_finish_failed?: number;
    /** Form layout. */
    layout?: "horizontal" | "vertical" | "inline";
    /** Form name. */
    name?: string;
    /** Whether fields are disabled. */
    disabled?: boolean;
    /** Label column layout. */
    labelCol?: any;
    /** Wrapper column layout. */
    wrapperCol?: any;
    /** Initial form field values. */
    initialValues?: Record<string, JSONValue>;
    /** Controlled field definitions. */
    fields?: Array<Record<string, JSONValue>>;
    /** Keep field values after fields are removed. */
    preserve?: boolean;
    /** Latest successfully submitted values. */
    values?: Record<string, JSONValue>;
    /** Latest validation errors, as JSON-safe error field objects. */
    errorFields?: any[];
    /** Browser autocomplete behavior for form controls. */
    autoComplete?: string;
    /** Whether labels display a trailing colon. */
    colon?: boolean;
    /** Root element type, or false to render no root element. */
    component?: false | string;
    /** Whether form values are cleared when the form is destroyed. */
    clearOnDestroy?: boolean;
    /** Custom validation feedback icons. */
    feedbackIcons?: any;
    /** Alignment of form item labels. */
    labelAlign?: "start" | "end" | "left" | "right";
    /** Whether long labels can wrap. */
    labelWrap?: boolean;
    /** Form-level label tooltip configuration. */
    tooltip?: React.ReactNode | Record<string, JSONValue>;
    /** Style used to mark required fields. */
    requiredMark?: boolean | "optional" | FunctionProps;
    /** Whether and how to scroll to the first validation error. */
    scrollToFirstError?: boolean | any;
    /** Default size of form controls. */
    size?: Size;
    /** Validation message templates. */
    validateMessages?: any;
    /** Event names that trigger validation. */
    validateTrigger?: string | string[];
    /** Default appearance variant of form controls. */
    variant?: "outlined" | "borderless" | "filled" | "underlined";
    /** Validate on field changes without displaying field errors. Normal submission still validates and shows errors. */
    validateOnly?: boolean;
    /** Latest result of silent validation, emitted when validateOnly is enabled. */
    valid?: boolean;
}
