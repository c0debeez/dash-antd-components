import React, { useCallback, useEffect, useRef, useState } from "react";
import AntdSlider from "antd/es/slider";
import { SliderProps } from "props/antd";
import { renderDashSlotAtPath, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

type SliderValue = number | number[];

type SliderDashProps = SliderProps & {
    completeValue?: SliderValue;
    n_change_completes?: number;
};

const normalizeMarks = (marks: unknown): unknown => {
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
                            "props",
                            "marks",
                            key,
                            "label",
                        ]),
                    },
                ];
            }
            return [key, renderDashSlotAtPath(mark as React.ReactNode, ["props", "marks", key])];
        })
    );
};

/** Slider */
const Slider = (props: SliderProps) => {
    const { children, defaultValue, loading_state, n_changes, setProps, value } = props;
    const dashProps = props as SliderDashProps;
    const { onChange: upstreamOnChange, onChangeComplete: upstreamOnChangeComplete } = props as SliderProps & {
        onChange?: (nextValue: SliderValue) => void;
        onChangeComplete?: (nextValue: SliderValue) => void;
    };
    const Component = AntdSlider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolvedProps = resolveAntdProps(props as unknown as Record<string, unknown>);
    const [localValue, setLocalValue] = useState<SliderValue | undefined>(value ?? defaultValue);
    const changesRef = useRef(n_changes || 0);
    const completesRef = useRef(dashProps.n_change_completes || 0);

    useEffect(() => {
        if (value !== undefined) {
            setLocalValue(value);
        }
    }, [value]);
    useEffect(() => {
        changesRef.current = n_changes || 0;
    }, [n_changes]);
    useEffect(() => {
        completesRef.current = dashProps.n_change_completes || 0;
    }, [dashProps.n_change_completes]);

    const onChange = useCallback(
        (nextValue: SliderValue) => {
            setLocalValue(nextValue);
            changesRef.current += 1;
            setProps?.({ value: nextValue, n_changes: changesRef.current });
            if (typeof upstreamOnChange === "function") {
                upstreamOnChange(nextValue);
            }
        },
        [setProps, upstreamOnChange]
    );
    const onChangeComplete = useCallback(
        (nextValue: SliderValue) => {
            setLocalValue(nextValue);
            completesRef.current += 1;
            setProps?.({
                completeValue: nextValue,
                n_change_completes: completesRef.current,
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
            marks={normalizeMarks(resolvedProps.marks)}
            value={localValue}
            onChange={onChange}
            onChangeComplete={onChangeComplete}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Slider;
