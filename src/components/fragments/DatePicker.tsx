import React, { useCallback, useMemo } from "react";
import AntdDatePicker from "antd/es/date-picker";
import dayjs from "dayjs";
import { DatePickerProps } from "props/antd";
import { cleanAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** DatePicker */
const DatePicker = (props: DatePickerProps) => {
    const { children, loading_state, n_changes, range, setProps, value } = props;
    const Component = (range ? AntdDatePicker.RangePicker : AntdDatePicker) as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const pickerValue = useMemo(() => {
        if (Array.isArray(value)) {
            return value.map((item) => (item ? dayjs(item) : null));
        }
        return value ? dayjs(value) : null;
    }, [value]);
    const onChange = useCallback(
        (_date: unknown, dateString: string | string[]) =>
            setProps?.({ value: dateString, n_changes: (n_changes || 0) + 1 }),
        [n_changes, setProps]
    );

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            value={pickerValue}
            onChange={onChange}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default DatePicker;
