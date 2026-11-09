import React from "react";
import type { Dayjs } from "dayjs";
import { normalizePickerComponents, renderDashSlotAtPath } from "utils/antd";
import { getContextPath } from "utils/dash3";
import { DatePickerType, parseDatePickerValue } from "utils/datePicker";

type PickerProps = Record<string, unknown>;

const normalizePresetValue = (
    value: unknown,
    picker: DatePickerType,
    format: unknown
): Dayjs | null | Array<Dayjs | null> => {
    if (Array.isArray(value)) {
        return value.map((item) => parseDatePickerValue(item, picker, format));
    }
    return parseDatePickerValue(value, picker, format);
};

/** Convert JSON-safe picker configuration values into the Dayjs values expected by Ant Design. */
export const normalizeDatePickerProps = (props: PickerProps, picker: DatePickerType, format: unknown): PickerProps => {
    const normalized = { ...props };
    const componentPath = getContextPath();
    if (normalized.components !== undefined) {
        normalized.components = normalizePickerComponents(normalized.components, componentPath);
    }

    for (const key of ["cellRender", "fullCellRender", "panelRender", "renderExtraFooter"] as const) {
        const renderer = normalized[key];
        if (typeof renderer === "function") {
            normalized[key] = (...args: unknown[]) =>
                renderDashSlotAtPath(renderer(...args) as React.ReactNode, [...componentPath, "props", key]);
        }
    }

    for (const key of ["minDate", "maxDate", "defaultValue", "defaultPickerValue", "pickerValue"] as const) {
        const value = normalized[key];
        if (value !== undefined && value !== null) {
            normalized[key] = normalizePresetValue(value, picker, format);
        }
    }

    if (normalized.showTime && typeof normalized.showTime === "object" && "defaultOpenValue" in normalized.showTime) {
        const showTime = normalized.showTime as Record<string, unknown>;
        normalized.showTime = {
            ...showTime,
            defaultOpenValue: normalizePresetValue(showTime.defaultOpenValue, picker, "HH:mm:ss"),
        };
    }

    if (Array.isArray(normalized.presets)) {
        normalized.presets = normalized.presets.map((preset, index) => {
            if (!preset || typeof preset !== "object") {
                return preset;
            }
            const item = preset as Record<string, unknown>;
            const value = item.value;
            return {
                ...item,
                label: renderDashSlotAtPath(item.label as React.ReactNode, [
                    ...componentPath,
                    "props",
                    "presets",
                    index,
                    "label",
                ]),
                value:
                    typeof value === "function"
                        ? () => normalizePresetValue(value(), picker, format)
                        : normalizePresetValue(value, picker, format),
            };
        });
    }

    return normalized;
};
