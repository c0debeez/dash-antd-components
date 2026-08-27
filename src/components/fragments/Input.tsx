import React from "react";
import AntdInput from "antd/es/input";
import { InputProps } from "props/dataEntry/Input";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Input */
const Input = (props: InputProps) => {
    const { children, loading_state } = props;
    const Component = AntdInput as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Input;
