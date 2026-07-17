import React from "react";
import AntdInputNumber from "antd/es/input-number";
import { InputNumberProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** InputNumber */
const InputNumber = (props: InputNumberProps) => {
    const { children, loading_state } = props;
    const Component = AntdInputNumber as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default InputNumber;
