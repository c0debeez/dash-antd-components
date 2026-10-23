import React, { useMemo, useRef } from "react";
import AntdCalendar from "antd/es/calendar";
import dayjs from "dayjs";
import { CalendarProps } from "props/dataDisplay/Calendar";
import { getLoadingState } from "utils/dash3";
import { cleanAntdProps, renderDashSlot, withDefaultConfigProvider } from "utils/antd";
import { resolveProp } from "utils/funcs";

/** Calendar with ISO-string values for Dash callbacks. */
const Calendar = (props: CalendarProps) => {
    const { loading_state, setProps, validRange, value } = props;
    const antdProps = cleanAntdProps(props as unknown as Record<string, unknown>);
    const resolved = resolveProp(antdProps, {
        component: "Calendar",
        id: props.id,
        props: antdProps,
    }) as Record<string, unknown>;
    const defaultValue = resolved.defaultValue;
    const calendarValue = useMemo(() => (value ? dayjs(value) : undefined), [value]);
    const calendarDefaultValue = useMemo(
        () => (typeof defaultValue === "string" ? dayjs(defaultValue) : undefined),
        [defaultValue]
    );
    const calendarRange = useMemo(
        () => (validRange ? ([dayjs(validRange[0]), dayjs(validRange[1])] as [dayjs.Dayjs, dayjs.Dayjs]) : undefined),
        [validRange]
    );
    const resolvedOnChange = resolved.onChange as ((value: string | null) => void) | undefined;
    const lastChangeRef = useRef<string | null | undefined>(value);
    lastChangeRef.current = value;
    const notifyChange = (nextValue: string | null) => {
        // Selecting today's default date may emit onSelect without onChange.
        if (lastChangeRef.current !== nextValue) {
            lastChangeRef.current = nextValue;
            resolvedOnChange?.(nextValue);
        }
    };
    const wrapCellRenderer = (renderer: unknown) =>
        typeof renderer === "function"
            ? (current: dayjs.Dayjs, info: { type?: string }) => renderDashSlot(renderer(current, info))
            : undefined;
    const resolvedHeaderRender = resolved.headerRender;
    const headerRender =
        typeof resolvedHeaderRender === "function"
            ? (...args: unknown[]) => renderDashSlot(resolvedHeaderRender(...args))
            : undefined;

    return withDefaultConfigProvider(
        <AntdCalendar
            {...(resolved as React.ComponentProps<typeof AntdCalendar>)}
            value={calendarValue}
            defaultValue={calendarDefaultValue}
            validRange={calendarRange}
            cellRender={wrapCellRenderer(resolved.cellRender)}
            fullCellRender={wrapCellRenderer(resolved.fullCellRender)}
            headerRender={headerRender as React.ComponentProps<typeof AntdCalendar>["headerRender"]}
            onChange={(date) => {
                const nextValue = date?.format("YYYY-MM-DD") || null;
                notifyChange(nextValue);
                setProps?.({ value: nextValue });
            }}
            onPanelChange={(date, mode) =>
                setProps?.({
                    value: date?.format("YYYY-MM-DD") || null,
                    mode,
                })
            }
            onSelect={(date, info) => {
                const nextValue = date?.format("YYYY-MM-DD") || null;
                notifyChange(nextValue);
                setProps?.({
                    value: nextValue,
                    selectSource: info.source,
                });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Calendar;
