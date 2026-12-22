import React from "react";
import AntdInput from "antd/es/input";
import { OTPInputProps } from "props/shared/compound";
import { renderDashSlotAtPath, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Input.OTP */
const OTPInput = (props: OTPInputProps) => {
    const { loading_state } = props;
    const componentPath = getContextPath();
    const resolvedProps = resolveAntdProps(
        props as unknown as Record<string, unknown>,
        componentPath
    ) as React.ComponentProps<typeof AntdInput.OTP>;
    const separator =
        typeof resolvedProps.separator === "function"
            ? (...args: unknown[]) =>
                  renderDashSlotAtPath((resolvedProps.separator as (...args: unknown[]) => React.ReactNode)(...args))
            : renderDashSlotAtPath(resolvedProps.separator, [...componentPath, "props", "separator"]);

    return (
        <AntdInput.OTP
            {...resolvedProps}
            {...useAntdDashEventProps(
                { ...(props as unknown as Record<string, unknown>), value: props.value },
                "keyboard"
            )}
            separator={separator}
            onInput={(inputValues) => props.setProps?.({ inputValues })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default OTPInput;
