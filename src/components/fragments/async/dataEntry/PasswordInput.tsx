import React from "react";
import AntdInput from "antd/es/input";
import { PasswordInputProps } from "props/shared/compound";
import { resolveAntdProps, useAntdDashEventProps } from "utils/antd";
/** Input.Password */
const PasswordInput = (props: PasswordInputProps) => {
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const visibilityToggleConfig =
        props.visibilityToggle && typeof props.visibilityToggle === "object" ? props.visibilityToggle : {};
    const visibilityToggle =
        props.visibilityToggle === false
            ? false
            : {
                  ...visibilityToggleConfig,
                  ...(props.visible === undefined ? {} : { visible: props.visible }),
                  onVisibleChange: (visible: boolean) => props.setProps?.({ visible }),
              };
    return (
        <AntdInput.Password
            {...(resolved as React.ComponentProps<typeof AntdInput.Password>)}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), value: props.value })}
            visibilityToggle={visibilityToggle}
        />
    );
};
export default PasswordInput;
