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
    const eventProps = useAntdDashEventProps({ ...dashProps, value: dashProps.value }, "keyboard");
    const resolvedProps = resolveAntdProps(
        Object.prototype.hasOwnProperty.call(dashProps, "options") ? { ...dashProps, options: undefined } : dashProps,
        componentPath
    );
    if (Object.prototype.hasOwnProperty.call(dashProps, "options")) {
        resolvedProps.options = normalizeOptions(dashProps.options, [...componentPath, "props", "options"]);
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
        if (value === undefined) return undefined;
        const convert = (item: unknown) => parseDatePickerValue(item, picker as DatePickerType, valueFormat);
        return Array.isArray(value) ? value.map(convert) : convert(value);
    }, [picker, value, valueFormat]);
    const componentPath = getContextPath();
    const resolvedProps = resolveAntdProps(dashProps, componentPath);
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

    return (
        <Component
            {...resolvedProps}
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
