import React from "react";
import AntdForm from "antd/es/form";
import { FormItemProps } from "props/dataEntry/FormItem";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** A named Ant Design form field that binds its child to a Form value. */
const FormItem = (props: FormItemProps) => {
    const { children, loading_state } = props;
    const Component = AntdForm.Item as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return withDefaultConfigProvider(
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default FormItem;
