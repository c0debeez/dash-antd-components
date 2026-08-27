import React, { useCallback } from "react";
import AntdForm from "antd/es/form";
import { FormProps } from "props/dataEntry/Form";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Form */
const Form = (props: FormProps) => {
    const { children, loading_state, n_finish_failed, n_submit, setProps } = props;
    const Component = AntdForm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onFinish = useCallback(
        (values: Record<string, unknown>) =>
            setProps?.({
                values: sanitizeForDash(values) as Record<string, unknown>,
                n_submit: (n_submit || 0) + 1,
            }),
        [n_submit, setProps]
    );
    const onFinishFailed = useCallback(
        (info: { errorFields?: unknown[]; values?: Record<string, unknown> }) => {
            const data = {
                values: sanitizeForDash(info.values || {}) as Record<string, unknown>,
                errorFields: sanitizeForDash(info.errorFields || []) as unknown[],
            };
            setProps?.({ ...data, n_finish_failed: (n_finish_failed || 0) + 1 });
        },
        [n_finish_failed, setProps]
    );

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            onFinish={onFinish}
            onFinishFailed={onFinishFailed}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Form;
