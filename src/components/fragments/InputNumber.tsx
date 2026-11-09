import React, { useCallback } from "react";
import AntdInputNumber from "antd/es/input-number";
import { InputNumberProps } from "props/dataEntry/InputNumber";
import {
    cleanAntdProps,
    normalizeInputSlots,
    renderDashSlot,
    useAntdDashEventProps,
    withDefaultConfigProvider,
} from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { isPlainObject, resolveProp } from "utils/funcs";

interface InputNumberStepInfo {
    offset: number | string;
    type: "up" | "down";
    emitter: "handler" | "keyboard" | "keydown" | "wheel";
}

type InputNumberRuntimeProps = InputNumberProps & {
    stepInfo?: InputNumberStepInfo;
    stepValue?: number | string | null;
};

/** InputNumber */
const InputNumber = (props: InputNumberProps) => {
    const {
        children,
        loading_state,
        setProps,
        stepInfo: _stepInfo,
        stepValue: _stepValue,
        ...antdProps
    } = props as InputNumberRuntimeProps;
    void _stepInfo;
    void _stepValue;

    const functionContext = { component: "InputNumber", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const controls = isPlainObject(resolvedAntdProps.controls)
        ? {
              ...resolvedAntdProps.controls,
              upIcon: renderDashSlot(resolvedAntdProps.controls.upIcon as React.ReactNode),
              downIcon: renderDashSlot(resolvedAntdProps.controls.downIcon as React.ReactNode),
          }
        : resolvedAntdProps.controls;
    const onStep = useCallback(
        (stepValue: number | string, stepInfo: InputNumberStepInfo) =>
            setProps?.({
                stepValue,
                stepInfo,
            }),
        [setProps]
    );
    const onClear = useCallback(() => {
        setProps?.({ n_clear: (props.n_clear ?? 0) + 1 });
    }, [props.n_clear, setProps]);
    const dashEventProps = useAntdDashEventProps({
        ...(props as unknown as Record<string, unknown>),
        value: props.value,
    });
    const Component = AntdInputNumber as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps)}
            {...dashEventProps}
            controls={controls}
            prefix={renderDashSlot(resolvedAntdProps.prefix as React.ReactNode)}
            suffix={renderDashSlot(resolvedAntdProps.suffix as React.ReactNode)}
            onStep={"stepValue" in props || "stepInfo" in props ? onStep : undefined}
            onClear={onClear}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default InputNumber;
