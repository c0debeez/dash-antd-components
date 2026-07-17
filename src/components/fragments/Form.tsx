import React, { useCallback } from "react";
import AntdForm from "antd/es/form";
import { FormProps } from "props/antd";
import { cleanAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Form */
const Form = (props: FormProps) => {
    const { children, loading_state, n_finish_failed, n_submits, setProps } = props;
    const Component = AntdForm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onFinish = useCallback(
        (values: Record<string, unknown>) => setProps?.({ values, n_submits: (n_submits || 0) + 1 }),
        [n_submits, setProps]
    );
    const onFinishFailed = useCallback(
        (info: { errorFields?: unknown[]; values?: Record<string, unknown> }) =>
            setProps?.({
                values: info.values || {},
                errorFields: info.errorFields || [],
                n_finish_failed: (n_finish_failed || 0) + 1,
            }),
        [n_finish_failed, setProps]
    );

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            onFinish={onFinish}
            onFinishFailed={onFinishFailed}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Form;
