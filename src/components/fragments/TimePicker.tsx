import { inputCounters } from "../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdTimePicker from "antd/es/time-picker";
import { TimePickerProps } from "props/dataEntry/TimePicker";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import {
    getTimePickerFormat,
    normalizeTimePickerProps,
    parseTimePickerValue,
    serializeTimePickerValue,
} from "./TimePickerShared";

/** TimePicker */
const TimePicker = (props: TimePickerProps) => {
    const { children, format, loading_state, setProps, use12Hours, value } = props;
    const timeFormat = getTimePickerFormat(format, use12Hours);
    const resolvedProps = normalizeTimePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>),
        timeFormat
    );
    delete resolvedProps.range;
    const resolvedOnClear = resolvedProps.onClear as (() => void) | undefined;
    const pickerValue = useMemo(
        () => (value === undefined ? undefined : parseTimePickerValue(value, timeFormat)),
        [timeFormat, value]
    );
    const resolvedOnChange = resolvedProps.onChange as ((value: unknown, timeString: string) => void) | undefined;
    const onChange = useCallback(
        (time: unknown, timeString: string) => {
            const nextValue = serializeTimePickerValue(time, timeString, timeFormat);
            resolvedOnChange?.(nextValue, timeString);
            setProps?.({ value: nextValue });
        },
        [resolvedOnChange, setProps, timeFormat]
    );
    const onClear = useCallback(() => {
        resolvedOnClear?.();
        setProps?.({ value: null });
    }, [resolvedOnClear, setProps]);

    return withDefaultConfigProvider(
        <AntdTimePicker
            {...resolvedProps}
            value={pickerValue}
            {...inputCounters(props as unknown as Record<string, unknown>)}
            onChange={onChange}
            onClear={onClear}
            onOpenChange={(open) => setProps?.({ open })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </AntdTimePicker>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default TimePicker;
