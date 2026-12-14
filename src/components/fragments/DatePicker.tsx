import { inputCounters } from "../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdDatePicker from "antd/es/date-picker";
import dayjs from "dayjs";
import buddhistEra from "dayjs/plugin/buddhistEra";
import { DatePickerProps } from "props/dataEntry/DatePicker";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { DatePickerType, parseDatePickerValue, serializeDatePickerValue } from "utils/datePicker";
import { getLoadingState } from "utils/dash3";
import { normalizeDatePickerProps } from "./DatePickerShared";

dayjs.extend(buddhistEra);

/** DatePicker */
const DatePicker = (props: DatePickerProps) => {
    const { children, format, loading_state, picker = "date", setProps, showTime, value } = props;
    const resolvedProps = normalizeDatePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>),
        picker as DatePickerType,
        format
    );
    const pickerValue = useMemo(() => {
        if (value === undefined) return undefined;
        if (Array.isArray(value)) {
            return value.map((item) => parseDatePickerValue(item, picker as DatePickerType, format));
        }
        return parseDatePickerValue(value, picker as DatePickerType, format);
    }, [format, picker, value]);
    const resolvedOnChange = resolvedProps.onChange as
        ((value: unknown, dateString: string | string[]) => void) | undefined;
    const onChange = useCallback(
        (date: unknown, dateString: string | string[]) => {
            const nextValue =
                date == null ? null : serializeDatePickerValue(date, dateString, format, Boolean(showTime));
            resolvedOnChange?.(nextValue, dateString);
            setProps?.({ value: nextValue });
        },
        [format, resolvedOnChange, setProps, showTime]
    );

    return withDefaultConfigProvider(
        <AntdDatePicker
            {...resolvedProps}
            value={pickerValue as React.ComponentProps<typeof AntdDatePicker>["value"]}
            {...inputCounters(props as unknown as Record<string, unknown>)}
            onChange={onChange}
            onOpenChange={(open) => setProps?.({ open })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </AntdDatePicker>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default DatePicker;
