import dayjs, { Dayjs } from "dayjs";
import advancedFormat from "dayjs/plugin/advancedFormat";
import customParseFormat from "dayjs/plugin/customParseFormat";
import localeData from "dayjs/plugin/localeData";
import quarterOfYear from "dayjs/plugin/quarterOfYear";
import weekOfYear from "dayjs/plugin/weekOfYear";
import weekYear from "dayjs/plugin/weekYear";
import weekday from "dayjs/plugin/weekday";

dayjs.extend(customParseFormat);
dayjs.extend(advancedFormat);
dayjs.extend(weekday);
dayjs.extend(localeData);
dayjs.extend(weekOfYear);
dayjs.extend(weekYear);
dayjs.extend(quarterOfYear);

export type DatePickerType = "date" | "week" | "month" | "quarter" | "year";

const DEFAULT_FORMATS: Record<DatePickerType, string> = {
    date: "YYYY-MM-DD",
    week: "gggg-wo",
    month: "YYYY-MM",
    quarter: "YYYY-[Q]Q",
    year: "YYYY",
};

const isFunctionProps = (value: unknown): value is { function: string } =>
    Boolean(value && typeof value === "object" && "function" in value);

const getStringFormats = (format: unknown, picker: DatePickerType): string[] => {
    if (typeof format === "string") return [format];
    if (Array.isArray(format)) return format.filter((item): item is string => typeof item === "string");
    if (format && typeof format === "object" && "format" in format && typeof format.format === "string") {
        return [format.format];
    }
    return [DEFAULT_FORMATS[picker]];
};

const parseDefaultWeek = (value: string): Dayjs | null => {
    const match = /^(\d{4})-(\d{1,2})(?:st|nd|rd|th|周)?$/.exec(value);
    if (!match) {
        return null;
    }

    const [, year, weekText] = match;
    const week = Number(weekText);
    const weekYearValue = Number(year);
    const locale = value.endsWith("周") ? "zh-cn" : "en";
    const firstWeek = dayjs(year, "YYYY", true).startOf("year").locale(locale);

    for (let offset = 0; offset <= 52; offset += 1) {
        const candidate = firstWeek.add(offset, "week");
        if (candidate.week() === week && candidate.weekYear() === weekYearValue) {
            return candidate;
        }
    }

    return null;
};

/** Parse JSON-safe Dash picker values using the same defaults as Ant Design. */
export const parseDatePickerValue = (
    value: unknown,
    picker: DatePickerType = "date",
    format?: unknown
): Dayjs | null => {
    if (value === null || value === undefined || value === "") {
        return null;
    }
    if (dayjs.isDayjs(value)) {
        return value;
    }

    const text = String(value);
    const valueFormats = getStringFormats(format, picker);
    const usesOrdinalWeekFormat =
        picker === "week" && valueFormats.some((item) => /(?:gggg|YYYY)-(?:wo|Wo)/.test(item));
    const weekValue = usesOrdinalWeekFormat ? parseDefaultWeek(text) : null;
    if (weekValue?.isValid()) {
        return weekValue;
    }

    for (const valueFormat of valueFormats) {
        const formattedValue = dayjs(text, valueFormat, true);
        if (formattedValue.isValid()) {
            return formattedValue;
        }
    }

    const fallbackValue = dayjs(text);
    return fallbackValue.isValid() ? fallbackValue : null;
};

/** Keep function-formatted picker values JSON-safe and parseable after Dash updates. */
export const serializeDatePickerValue = (
    date: unknown,
    dateString: string | string[],
    format: unknown,
    showTime = false
): string | string[] => {
    const hasFunctionFormat = isFunctionProps(format) || (Array.isArray(format) && format.some(isFunctionProps));
    if (!hasFunctionFormat) {
        if (format === undefined) return dateString;
        const [pattern] = getStringFormats(format, "date");
        // AM/PM and month names follow the UI locale; Dash values must remain parseable.
        const serializeFormatted = (item: unknown, fallback: string) =>
            dayjs.isDayjs(item) && item.isValid() ? item.locale("en").format(pattern) : fallback;
        return Array.isArray(date)
            ? date.map((item, index) =>
                  serializeFormatted(item, Array.isArray(dateString) ? (dateString[index] ?? "") : dateString)
              )
            : serializeFormatted(date, Array.isArray(dateString) ? (dateString[0] ?? "") : dateString);
    }

    const serialize = (item: unknown) => {
        const value = dayjs.isDayjs(item) ? item : dayjs(item as string);
        return value.isValid() ? value.format(showTime ? "YYYY-MM-DD HH:mm:ss" : "YYYY-MM-DD") : "";
    };
    return Array.isArray(date) ? date.map(serialize) : serialize(date);
};
