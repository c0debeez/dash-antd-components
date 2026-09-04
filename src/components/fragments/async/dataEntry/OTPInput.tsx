import React from "react";
import AntdInput from "antd/es/input";
import { OTPInputProps } from "props/shared/compound";
import { renderDashSlotAtPath, resolveAntdProps, useAntdDashEventProps } from "utils/antd";

/** Input.OTP */
const OTPInput = (props: OTPInputProps) => {
    const resolvedProps = resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
        typeof AntdInput.OTP
    >;
    const separator =
        typeof resolvedProps.separator === "function"
            ? (...args: unknown[]) =>
                  renderDashSlotAtPath((resolvedProps.separator as (...args: unknown[]) => React.ReactNode)(...args), [
                      "separator",
                  ])
            : renderDashSlotAtPath(resolvedProps.separator, ["separator"]);

    return (
        <AntdInput.OTP
            {...resolvedProps}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
            separator={separator}
            onInput={(inputValues) => props.setProps?.({ inputValues })}
        />
    );
};

export default OTPInput;
