import React from "react";
import AntdInput from "antd/es/input";
import { PasswordInputProps } from "props/compound";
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
                  onVisibleChange: (visible: boolean) =>
                      props.setProps?.({ visible, n_visible_changes: (props.n_visible_changes || 0) + 1 }),
              };
    return (
        <AntdInput.Password
            {...(resolved as React.ComponentProps<typeof AntdInput.Password>)}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            visibilityToggle={visibilityToggle}
        />
    );
};
export default PasswordInput;
