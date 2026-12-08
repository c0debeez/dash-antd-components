import React, { useCallback } from "react";
import AntdSwitch from "antd/es/switch";
import { SwitchProps } from "props/dataEntry/Switch";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type SwitchRuntimeProps = SwitchProps & {
    clickedChecked?: boolean;
    n_blur?: number;
    n_clicks?: number;
};

/** Switch */
const Switch = (props: SwitchProps) => {
    const {
        children,
        clickedChecked: _clickedChecked,
        loading_state,
        n_blur,
        n_clicks,
        setProps,
        ...antdProps
    } = props as SwitchRuntimeProps;
    void _clickedChecked;
    const resolvedProps = resolveAntdProps(antdProps as unknown as Record<string, unknown>) as React.ComponentProps<
        typeof AntdSwitch
    >;
    const onFieldChange = resolvedProps.onChange;
    const Component = AntdSwitch as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (checked: boolean, event: React.MouseEvent<HTMLButtonElement>) => {
            onFieldChange?.(checked, event);
            setProps?.({
                checked,
                ...("value" in props ? { value: checked } : {}),
            });
        },
        [onFieldChange, props, setProps]
    );
    const onClick = useCallback(
        (checked: boolean) =>
            setProps?.({
                clickedChecked: checked,
                n_clicks: (n_clicks || 0) + 1,
            }),
        [n_clicks, setProps]
    );
    const onBlur = useCallback(() => setProps?.({ n_blur: (n_blur || 0) + 1 }), [n_blur, setProps]);

    return (
        <Component
            {...resolvedProps}
            checkedChildren={renderDashSlot(resolvedProps.checkedChildren)}
            unCheckedChildren={renderDashSlot(resolvedProps.unCheckedChildren)}
            onChange={onChange}
            onClick={onClick}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Switch;
