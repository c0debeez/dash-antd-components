import { inputCounters } from "../../../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdTimePicker from "antd/es/time-picker";
import { TimeRangePickerProps } from "props/shared/compound";
import { renderDashSlot, resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import {
    getTimePickerFormat,
    normalizeTimePickerProps,
    parseTimePickerValue,
    serializeTimePickerValue,
} from "../../TimePickerShared";

/** TimePicker.RangePicker */
const TimeRangePicker = (props: TimeRangePickerProps) => {
    const { children, format, loading_state, setProps, use12Hours, value } = props;
    const timeFormat = getTimePickerFormat(format, use12Hours);
    const resolvedProps = normalizeTimePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>),
        timeFormat
    );
    const resolvedOnClear = resolvedProps.onClear as (() => void) | undefined;
    const pickerValue = useMemo(() => {
        if (value === undefined) return undefined;
        if (!Array.isArray(value)) {
            return null;
        }
        return value.map((item) => parseTimePickerValue(item, timeFormat));
    }, [timeFormat, value]);
    const resolvedOnChange = resolvedProps.onChange as
        ((value: unknown, timeString: [string, string]) => void) | undefined;
    const onChange = useCallback(
        (time: unknown, timeString: [string, string]) => {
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
        <AntdTimePicker.RangePicker
            {...resolvedProps}
            value={pickerValue as React.ComponentProps<typeof AntdTimePicker.RangePicker>["value"]}
            {...inputCounters(props as unknown as Record<string, unknown>)}
            onChange={onChange}
            onClear={onClear}
            onOpenChange={(open) => setProps?.({ open })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdTimePicker.RangePicker>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default TimeRangePicker;
