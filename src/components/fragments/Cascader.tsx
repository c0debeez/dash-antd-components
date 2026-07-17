import React from "react";
import AntdCascader from "antd/es/cascader";
import { CascaderProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Cascader */
const Cascader = (props: CascaderProps) => {
    const { children, loading_state } = props;
    const Component = AntdCascader as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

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

export default Cascader;
