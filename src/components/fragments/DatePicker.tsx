import { usePickerEvents } from "../../hooks/useDashInputEvents";
import React, { useCallback, useMemo } from "react";
import AntdDatePicker from "antd/es/date-picker";
import dayjs from "dayjs";
import buddhistEra from "dayjs/plugin/buddhistEra";
import { DatePickerProps } from "props/dataEntry/DatePicker";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";
import { DatePickerType, parseDatePickerValue, serializeDatePickerValue } from "utils/datePicker";
import { getContextPath, getLoadingState } from "utils/dash3";
import { normalizeDatePickerProps } from "./DatePickerShared";

dayjs.extend(buddhistEra);

/** DatePicker */
const DatePicker = (props: DatePickerProps) => {
    const { format, loading_state, picker = "date", showTime } = props;
    const componentPath = getContextPath();
    const { value, change, counters, onOpenChange } = usePickerEvents(props);
    const resolvedProps = normalizeDatePickerProps(
        resolveAntdProps(props as unknown as Record<string, unknown>, componentPath),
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
        (date: unknown, dateString: string | string[] | null) => {
            const normalizedDateString = dateString ?? "";
            const nextValue =
                date == null ? null : serializeDatePickerValue(date, normalizedDateString, format, Boolean(showTime));
            resolvedOnChange?.(nextValue, normalizedDateString);
            change(nextValue);
        },
        [format, resolvedOnChange, change, showTime]
    );

    return withDefaultConfigProvider(
        <AntdDatePicker
            {...resolvedProps}
            value={pickerValue as React.ComponentProps<typeof AntdDatePicker>["value"]}
            {...counters}
            onChange={onChange}
            onOpenChange={onOpenChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default DatePicker;
