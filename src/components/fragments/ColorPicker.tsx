import React, { useCallback } from "react";
import AntdColorPicker from "antd/es/color-picker";
import { ColorPickerProps } from "props/antd";
import { cleanAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** ColorPicker */
const ColorPicker = (props: ColorPickerProps) => {
    const { children, loading_state, n_changes, setProps } = props;
    const Component = AntdColorPicker as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (_color: unknown, css: string) => setProps?.({ value: css, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            onChange={onChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default ColorPicker;
