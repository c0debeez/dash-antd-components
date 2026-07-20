import React, { useCallback, useMemo } from "react";
import {
    cleanAntdProps,
    normalizeUploadFileList,
    renderDashSlot,
    resolveAntdProps,
    sanitizeForDash,
    useAntdDashEventProps,
} from "utils/antd";
import { DatePickerType, parseDatePickerValue, serializeDatePickerValue } from "utils/datePicker";
import { getLoadingState } from "utils/dash3";

interface CompoundProps {
    component: React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    dashProps: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    eventMode?: "controlled" | "upload" | "none";
}

/** Shared runtime for directly renderable Ant Design compound components. */
export const Compound = ({ component: Component, dashProps, eventMode = "controlled" }: CompoundProps) => {
    const { children, loading_state, n_changes, n_drops, setProps } = dashProps;
    const eventProps = useAntdDashEventProps(dashProps);
    const uploadEvents = {
        onChange: (info: { fileList?: unknown[] }) =>
            setProps?.({ fileList: normalizeUploadFileList(info.fileList), n_changes: (n_changes || 0) + 1 }),
        onDrop: (event: React.DragEvent) =>
            setProps?.({ dropInfo: sanitizeForDash(event.dataTransfer), n_drops: (n_drops || 0) + 1 }),
    };

    return (
        <Component
            {...resolveAntdProps(dashProps)}
            {...(eventMode === "controlled" ? eventProps : eventMode === "upload" ? uploadEvents : {})}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

interface PickerAdapterProps extends CompoundProps {
    formatFallback?: string;
}

/** Convert Dash date/time strings to Dayjs values and serialize changes back to strings. */
export const PickerAdapter = ({ component: Component, dashProps, formatFallback }: PickerAdapterProps) => {
    const {
        children,
        format,
        loading_state,
        n_changes,
        n_open_changes,
        picker = "date",
        setProps,
        showTime,
        value,
    } = dashProps;
    const valueFormat = format ?? formatFallback;
    const pickerValue = useMemo(() => {
        const convert = (item: unknown) => parseDatePickerValue(item, picker as DatePickerType, valueFormat);
        return Array.isArray(value) ? value.map(convert) : convert(value);
    }, [picker, value, valueFormat]);
    const onChange = useCallback(
        (date: unknown, dateString: string | string[]) =>
            setProps?.({
                value: serializeDatePickerValue(date, dateString, format, Boolean(showTime)),
                n_changes: (n_changes || 0) + 1,
            }),
        [format, n_changes, setProps, showTime]
    );

    return (
        <Component
            {...resolveAntdProps(dashProps)}
            value={pickerValue}
            onChange={onChange}
            onOpenChange={(open: boolean) => setProps?.({ open, n_open_changes: (n_open_changes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export const cleanCompoundProps = cleanAntdProps;
