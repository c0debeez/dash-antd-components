import React from "react";
import AntdProgress from "antd/es/progress";
import { ProgressProps } from "props/antd";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Progress */
const Progress = (props: ProgressProps) => {
    const { children, loading_state } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdProgress as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component {...resolved} data-dash-is-loading={getLoadingState(loading_state) || undefined}>
            {children}
        </Component>
    );
};

export default Progress;
