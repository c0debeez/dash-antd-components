import { usePickerEvents } from "../../../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdTimePicker from "antd/es/time-picker";
import { TimeRangePickerProps } from "props/shared/compound";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";
import {
    getTimePickerFormat,
    normalizeTimePickerProps,
    parseTimePickerValue,
    serializeTimePickerValue,
} from "../../TimePickerShared";

/** TimePicker.RangePicker */
const TimeRangePicker = (props: TimeRangePickerProps) => {
    const { format, loading_state, use12Hours } = props;
    const componentPath = getContextPath();
    const { value, change, counters, onOpenChange } = usePickerEvents(props);
    const timeFormat = getTimePickerFormat(format, use12Hours);
    const resolvedProps = normalizeTimePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>, componentPath),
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
            change(nextValue);
        },
        [resolvedOnChange, change, timeFormat]
    );
    const onClear = useCallback(() => {
        resolvedOnClear?.();
        change(null);
    }, [resolvedOnClear, change]);

    return withDefaultConfigProvider(
        <AntdTimePicker.RangePicker
            {...resolvedProps}
            value={pickerValue as React.ComponentProps<typeof AntdTimePicker.RangePicker>["value"]}
            {...counters}
            onChange={onChange}
            onClear={onClear}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default TimeRangePicker;
