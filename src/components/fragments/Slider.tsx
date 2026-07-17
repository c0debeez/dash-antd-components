import React, { useCallback, useEffect, useState } from "react";
import AntdSlider from "antd/es/slider";
import { SliderProps } from "props/antd";
import { cleanAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Slider */
const Slider = (props: SliderProps) => {
    const { children, loading_state, n_changes, setProps, value } = props;
    const { onChange: upstreamOnChange, onChangeComplete: upstreamOnChangeComplete } = props as SliderProps & {
        onChange?: (nextValue: number | number[]) => void;
        onChangeComplete?: (nextValue: number | number[]) => void;
    };
    const Component = AntdSlider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const [localValue, setLocalValue] = useState(value);

    useEffect(() => {
        setLocalValue(value);
    }, [value]);

    const onChange = useCallback(
        (nextValue: number | number[]) => {
            setLocalValue(nextValue);
            if (typeof upstreamOnChange === "function") {
                upstreamOnChange(nextValue);
            }
        },
        [upstreamOnChange]
    );
    const onChangeComplete = useCallback(
        (nextValue: number | number[]) => {
            setLocalValue(nextValue);
            setProps?.({ value: nextValue, n_changes: (n_changes || 0) + 1 });
            if (typeof upstreamOnChangeComplete === "function") {
                upstreamOnChangeComplete(nextValue);
            }
        },
        [n_changes, setProps, upstreamOnChangeComplete]
    );

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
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
