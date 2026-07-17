import React, { useMemo } from "react";
import AntdCalendar from "antd/es/calendar";
import dayjs from "dayjs";
import { CalendarProps } from "props/dataDisplay";
import { getLoadingState } from "utils/dash3";
import { resolveAntdProps, withDefaultConfigProvider } from "utils/antd";

/** Calendar with ISO-string values for Dash callbacks. */
const Calendar = (props: CalendarProps) => {
    const { loading_state, n_changes, n_panel_changes, n_selects, setProps, validRange, value } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const calendarValue = useMemo(() => (value ? dayjs(value) : undefined), [value]);
    const calendarRange = useMemo(
        () => (validRange ? ([dayjs(validRange[0]), dayjs(validRange[1])] as [dayjs.Dayjs, dayjs.Dayjs]) : undefined),
        [validRange]
    );

    return withDefaultConfigProvider(
        <AntdCalendar
            {...(resolved as React.ComponentProps<typeof AntdCalendar>)}
            value={calendarValue}
            validRange={calendarRange}
            onChange={(date) =>
                setProps?.({ value: date?.format("YYYY-MM-DD") || null, n_changes: (n_changes || 0) + 1 })
            }
            onPanelChange={(date, mode) =>
                setProps?.({
                    value: date?.format("YYYY-MM-DD") || null,
                    mode,
                    n_panel_changes: (n_panel_changes || 0) + 1,
                })
            }
            onSelect={(date, info) =>
                setProps?.({
                    value: date?.format("YYYY-MM-DD") || null,
                    selectSource: info.source,
                    n_selects: (n_selects || 0) + 1,
                })
            }
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Calendar;
