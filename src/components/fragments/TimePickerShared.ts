import React from "react";
import dayjs, { Dayjs } from "dayjs";
import customParseFormat from "dayjs/plugin/customParseFormat";
import { normalizePickerComponents, renderDashSlotAtPath } from "utils/antd";
import { getContextPath } from "utils/dash3";

dayjs.extend(customParseFormat);

type PickerProps = Record<string, unknown>;

/** Resolve the effective format used to exchange JSON-safe time strings with Dash. */
export const getTimePickerFormat = (format: unknown, use12Hours = false): string => {
    if (typeof format === "string") {
        return format;
    }
    return use12Hours ? "hh:mm:ss A" : "HH:mm:ss";
};

/** Convert a JSON-safe time value into the Dayjs value expected by Ant Design. */
export const parseTimePickerValue = (value: unknown, format: string): Dayjs | null => {
    if (value === null || value === undefined || value === "") {
        return null;
    }
    if (dayjs.isDayjs(value)) {
        return value;
    }
    const formats = format === "hh:mm:ss A" ? [format, "h:mm:ss a", "hh:mm:ss a", "h:mm:ss A"] : format;
    const strictValue = dayjs(String(value), formats, true);
    if (strictValue.isValid()) {
        return strictValue;
    }
    const fallbackValue = dayjs(String(value));
    return fallbackValue.isValid() ? fallbackValue : null;
};

/** Locale-neutral strings round trip even when the picker displays localized AM/PM. */
export const serializeTimePickerValue = (
    value: unknown,
    text: string | string[],
    format: string
): string | string[] | null => {
    if (value == null) return null;
    const serialize = (item: unknown, fallback: string) =>
        dayjs.isDayjs(item) && item.isValid() ? item.locale("en").format(format) : fallback;
    return Array.isArray(value)
        ? value.map((item, index) => serialize(item, Array.isArray(text) ? (text[index] ?? "") : text))
        : serialize(value, Array.isArray(text) ? (text[0] ?? "") : text);
};

const normalizeTimeValue = (value: unknown, format: string): Dayjs | null | Array<Dayjs | null> =>
    Array.isArray(value)
        ? value.map((item) => parseTimePickerValue(item, format))
        : parseTimePickerValue(value, format);

/** Convert default and preset time strings before forwarding picker configuration to Ant Design. */
export const normalizeTimePickerProps = (props: PickerProps, format: string): PickerProps => {
    const normalized = { ...props };
    const componentPath = getContextPath();
    if (normalized.components !== undefined) {
        normalized.components = normalizePickerComponents(normalized.components, componentPath);
    }

    for (const key of ["defaultValue", "defaultOpenValue", "pickerValue"] as const) {
        const value = normalized[key];
        if (value !== undefined && value !== null) {
            normalized[key] = normalizeTimeValue(value, format);
        }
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
                        ? () => normalizeTimeValue(value(), format)
                        : normalizeTimeValue(value, format),
            };
        });
    }

    return normalized;
};
