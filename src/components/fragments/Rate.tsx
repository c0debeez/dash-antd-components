import React from "react";
import AntdRate from "antd/es/rate";
import { RateProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Rate */
const Rate = (props: RateProps) => {
    const { children, loading_state } = props;
    const Component = AntdRate as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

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

export default Rate;
