import React, { useCallback, useMemo } from "react";
import AntdTimePicker from "antd/es/time-picker";
import dayjs from "dayjs";
import customParseFormat from "dayjs/plugin/customParseFormat";
import { TimePickerProps } from "props/antd";
import { cleanAntdProps, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

dayjs.extend(customParseFormat);

/** TimePicker */
const TimePicker = (props: TimePickerProps) => {
    const { children, loading_state, n_changes, range, setProps, value } = props;
    const Component = (range ? AntdTimePicker.RangePicker : AntdTimePicker) as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const timeFormat = props.format ?? (props.use12Hours ? "h:mm:ss a" : "HH:mm:ss");
    const pickerValue = useMemo(() => {
        if (Array.isArray(value)) {
            return value.map((item) => (item ? dayjs(item, timeFormat) : null));
        }
        return value ? dayjs(value, timeFormat) : null;
    }, [timeFormat, value]);
    const onChange = useCallback(
        (_time: unknown, timeString: string | string[]) =>
            setProps?.({ value: timeString, n_changes: (n_changes || 0) + 1 }),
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

export default TimePicker;
