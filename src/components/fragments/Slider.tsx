import React, { useCallback, useEffect, useState } from "react";
import AntdSlider from "antd/es/slider";
import { SliderProps } from "props/dataEntry/Slider";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

type SliderValue = number | number[];

const normalizeMarks = (marks: unknown, componentPath: unknown[]): unknown => {
    if (!marks || typeof marks !== "object" || Array.isArray(marks)) {
        return marks;
    }

    return Object.fromEntries(
        Object.entries(marks as Record<string, unknown>).map(([key, mark]) => {
            if (mark && typeof mark === "object" && !Array.isArray(mark) && "label" in mark) {
                return [
                    key,
                    {
                        ...(mark as Record<string, unknown>),
                        label: renderDashSlotAtPath((mark as { label: React.ReactNode }).label, [
                            ...componentPath,
                            "props",
                            "marks",
                            key,
                            "label",
                        ]),
                    },
                ];
            }
            return [key, renderDashSlotAtPath(mark as React.ReactNode, [...componentPath, "props", "marks", key])];
        })
    );
};

/** Slider */
const Slider = (props: SliderProps) => {
    const { defaultValue, loading_state, setProps, value } = props;
    const { onChange: upstreamOnChange, onChangeComplete: upstreamOnChangeComplete } = props as SliderProps & {
        onChange?: (nextValue: SliderValue) => void;
        onChangeComplete?: (nextValue: SliderValue) => void;
    };
    const componentPath = getContextPath();
    const Component = AntdSlider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolvedProps = resolveAntdProps(props as unknown as Record<string, unknown>, componentPath);
    const [localValue, setLocalValue] = useState<SliderValue | undefined>(value ?? defaultValue);

    useEffect(() => {
        if (value !== undefined) {
            setLocalValue(value);
        }
    }, [value]);
    const onChange = useCallback(
        (nextValue: SliderValue) => {
            setLocalValue(nextValue);
            setProps?.({ value: nextValue });
            if (typeof upstreamOnChange === "function") {
                upstreamOnChange(nextValue);
            }
        },
        [setProps, upstreamOnChange]
    );
    const onChangeComplete = useCallback(
        (nextValue: SliderValue) => {
            setLocalValue(nextValue);
            setProps?.({
                completeValue: nextValue,
            });
            if (typeof upstreamOnChangeComplete === "function") {
                upstreamOnChangeComplete(nextValue);
            }
        },
        [setProps, upstreamOnChangeComplete]
    );

    return (
        <Component
            {...resolvedProps}
            marks={normalizeMarks(resolvedProps.marks, componentPath)}
            value={localValue}
            onChange={onChange}
            onChangeComplete={onChangeComplete}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Slider;
