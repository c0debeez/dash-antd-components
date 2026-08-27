import React, { useCallback } from "react";
import AntdCheckbox from "antd/es/checkbox";
import { CheckboxProps } from "props/dataEntry/Checkbox";
import { resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Checkbox */
const Checkbox = (props: CheckboxProps) => {
    const { checked, children, loading_state, n_blur, setProps } = props;
    const Component = AntdCheckbox as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (event: { target: { checked: boolean } }) =>
            setProps?.({
                checked: event.target.checked,
            }),
        [setProps]
    );
    const onBlur = useCallback(() => setProps?.({ n_blur: (n_blur || 0) + 1 }), [n_blur, setProps]);

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            checked={checked}
            onChange={onChange}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Checkbox;
