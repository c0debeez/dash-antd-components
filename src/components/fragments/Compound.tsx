import React, { useCallback, useMemo } from "react";
import {
    cleanAntdProps,
    normalizeOptions,
    normalizeUploadFileList,
    renderDashSlot,
    resolveAntdProps,
    sanitizeForDash,
    useAntdDashEventProps,
} from "utils/antd";
import { DatePickerType, parseDatePickerValue, serializeDatePickerValue } from "utils/datePicker";
import { getContextPath, getLoadingState } from "utils/dash3";

interface CompoundProps {
    component: React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    dashProps: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    eventMode?: "controlled" | "upload" | "none";
}

/** Shared runtime for directly renderable Ant Design compound components. */
export const Compound = ({ component: Component, dashProps, eventMode = "controlled" }: CompoundProps) => {
    const { children, loading_state, setProps } = dashProps;
    const componentPath = getContextPath();
    const eventProps = useAntdDashEventProps({ ...dashProps, value: dashProps.value });
    const resolvedProps = resolveAntdProps(dashProps);
    if (Object.prototype.hasOwnProperty.call(resolvedProps, "options")) {
        resolvedProps.options = normalizeOptions(resolvedProps.options, [...componentPath, "props", "options"]);
    }
    const uploadEvents = {
        onChange: (info: { fileList?: unknown[] }) => setProps?.({ fileList: normalizeUploadFileList(info.fileList) }),
        onDrop: (event: React.DragEvent) => setProps?.({ dropInfo: sanitizeForDash(event.dataTransfer) }),
    };

    return (
        <Component
            {...resolvedProps}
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
    const { children, format, loading_state, picker = "date", setProps, showTime, value } = dashProps;
    const valueFormat = format ?? formatFallback;
    const pickerValue = useMemo(() => {
        const convert = (item: unknown) => parseDatePickerValue(item, picker as DatePickerType, valueFormat);
        return Array.isArray(value) ? value.map(convert) : convert(value);
    }, [picker, value, valueFormat]);
    const onChange = useCallback(
        (date: unknown, dateString: string | string[]) =>
            setProps?.({
                value: serializeDatePickerValue(date, dateString, format, Boolean(showTime)),
            }),
        [format, setProps, showTime]
    );

    return (
        <Component
            {...resolveAntdProps(dashProps)}
            value={pickerValue}
            onChange={onChange}
            onOpenChange={(open: boolean) => setProps?.({ open })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export const cleanCompoundProps = cleanAntdProps;
