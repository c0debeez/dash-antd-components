import React, { useCallback, useRef } from "react";
import AntdSwitch from "antd/es/switch";
import { SwitchProps } from "props/dataEntry/Switch";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

type SwitchRuntimeProps = SwitchProps & {
    clickedChecked?: boolean;
    n_blur?: number;
    n_clicks?: number;
};

/** Switch */
const Switch = (props: SwitchProps) => {
    const {
        clickedChecked: _clickedChecked,
        loading_state,
        n_blur,
        n_clicks,
        setProps,
        ...antdProps
    } = props as SwitchRuntimeProps;
    void _clickedChecked;
    const componentPath = getContextPath();
    const resolvedProps = resolveAntdProps(
        antdProps as unknown as Record<string, unknown>,
        componentPath
    ) as React.ComponentProps<typeof AntdSwitch>;
    const onFieldChange = resolvedProps.onChange;
    const prevChecked = useRef(props.checked);
    const prevValue = useRef(props.value);
    let controlledChecked: boolean | undefined;
    if (props.checked !== undefined && props.value !== undefined) {
        if (props.value !== prevValue.current && props.checked === prevChecked.current) {
            controlledChecked = props.value;
        } else {
            controlledChecked = props.checked;
        }
    } else {
        controlledChecked = props.checked ?? props.value;
    }
    prevChecked.current = props.checked;
    prevValue.current = props.value;
    const Component = AntdSwitch as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const onChange = useCallback(
        (checked: boolean, event: React.MouseEvent<HTMLButtonElement>) => {
            onFieldChange?.(checked, event);
            setProps?.({
                checked,
                value: checked,
            });
        },
        [onFieldChange, setProps]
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
            checked={controlledChecked}
            value={controlledChecked}
            checkedChildren={renderDashSlotAtPath(resolvedProps.checkedChildren, [
                ...componentPath,
                "props",
                "checkedChildren",
            ])}
            unCheckedChildren={renderDashSlotAtPath(resolvedProps.unCheckedChildren, [
                ...componentPath,
                "props",
                "unCheckedChildren",
            ])}
            onChange={onChange}
            onClick={onClick}
            onBlur={onBlur}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Switch;
