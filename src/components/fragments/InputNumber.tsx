import { useDashInputEvents } from "../../hooks/useDashInputEvents";
import React, { useCallback } from "react";
import AntdInputNumber from "antd/es/input-number";
import { InputNumberProps } from "props/dataEntry/InputNumber";
import { cleanAntdProps, normalizeInputSlots, renderDashSlotAtPath, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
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
        loading_state,
        setProps,
        stepInfo: _stepInfo,
        stepValue: _stepValue,
        ...antdProps
    } = props as InputNumberRuntimeProps;
    void _stepInfo;
    void _stepValue;

    const componentPath = getContextPath();
    const functionContext = { component: "InputNumber", id: antdProps.id, props };
    const resolvedAntdProps = resolveProp(
        cleanAntdProps(antdProps as unknown as Record<string, unknown>),
        functionContext
    ) as Record<string, unknown>;
    const controls = isPlainObject(resolvedAntdProps.controls)
        ? {
              ...resolvedAntdProps.controls,
              upIcon: renderDashSlotAtPath(resolvedAntdProps.controls.upIcon as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "controls",
                  "upIcon",
              ]),
              downIcon: renderDashSlotAtPath(resolvedAntdProps.controls.downIcon as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "controls",
                  "downIcon",
              ]),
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
    const dashEventProps = useDashInputEvents(props as unknown as Record<string, unknown>);
    const Component = AntdInputNumber as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return withDefaultConfigProvider(
        <Component
            {...normalizeInputSlots(resolvedAntdProps, [...componentPath, "props"])}
            {...dashEventProps}
            controls={controls}
            prefix={renderDashSlotAtPath(resolvedAntdProps.prefix as React.ReactNode, [
                ...componentPath,
                "props",
                "prefix",
            ])}
            suffix={renderDashSlotAtPath(resolvedAntdProps.suffix as React.ReactNode, [
                ...componentPath,
                "props",
                "suffix",
            ])}
            onStep={onStep}
            onClear={onClear}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default InputNumber;
