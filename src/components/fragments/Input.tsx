import React from "react";
import AntdInput from "antd/es/input";
import { InputProps } from "props/antd";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type InputDashProps = InputProps & {
    n_clears?: number;
};

/** Input */
const Input = (props: InputProps) => {
    const { children, loading_state } = props;
    const { n_clears } = props as InputDashProps;
    const Component = AntdInput as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const clearProps: Partial<InputDashProps> = {
        n_clears: (n_clears || 0) + 1,
    };

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            onClear={() => props.setProps?.(clearProps)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Input;
