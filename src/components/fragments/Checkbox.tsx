import React from "react";
import AntdCheckbox from "antd/es/checkbox";
import { CheckboxProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Checkbox */
const Checkbox = (props: CheckboxProps) => {
    const { children, loading_state } = props;
    const Component = AntdCheckbox as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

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

export default Checkbox;
