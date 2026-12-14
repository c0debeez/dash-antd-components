import { useDashInputEvents } from "../../hooks/useDashInputEvents";
import React from "react";
import AntdInput from "antd/es/input";
import { InputProps } from "props/dataEntry/Input";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Input */
const Input = (props: InputProps) => {
    const { children, loading_state } = props;
    const Component = AntdInput as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            {...useDashInputEvents(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Input;
