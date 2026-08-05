import React, { useCallback, useMemo } from "react";
import AntdTimePicker from "antd/es/time-picker";
import { TimePickerProps } from "props/antd";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { getTimePickerFormat, normalizeTimePickerProps, parseTimePickerValue } from "./TimePickerShared";

/** TimePicker */
const TimePicker = (props: TimePickerProps) => {
    const { children, format, loading_state, n_changes, setProps, use12Hours, value } = props;
    const dashProps = props as TimePickerProps & { n_clears?: number };
    const timeFormat = getTimePickerFormat(format, use12Hours);
    const resolvedProps = normalizeTimePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>),
        timeFormat
    );
    delete resolvedProps.range;
    const resolvedOnClear = resolvedProps.onClear as (() => void) | undefined;
    const pickerValue = useMemo(() => parseTimePickerValue(value, timeFormat), [timeFormat, value]);
    const onChange = useCallback(
        (_time: unknown, timeString: string) => setProps?.({ value: timeString, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );
    const onClear = useCallback(() => {
        resolvedOnClear?.();
        setProps?.({ n_clears: (dashProps.n_clears || 0) + 1 });
    }, [dashProps.n_clears, resolvedOnClear, setProps]);

    return withDefaultConfigProvider(
        <AntdTimePicker
            {...resolvedProps}
            value={pickerValue}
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
