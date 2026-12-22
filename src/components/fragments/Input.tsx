import { useDashInputEvents } from "../../hooks/useDashInputEvents";
import React from "react";
import AntdInput from "antd/es/input";
import { InputProps } from "props/dataEntry/Input";
import { resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Input */
const Input = (props: InputProps) => {
    const { loading_state } = props;
    const componentPath = getContextPath();
    const Component = AntdInput as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>, componentPath)}
            {...useDashInputEvents(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Input;
