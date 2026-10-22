import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CalendarProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Customize cell content */
    cellRender?: FunctionProps;
    /** Function that specifies the dates that cannot be selected, currentDate is same dayjs object as value prop which you shouldn't mutate it (https://github.com/ant-design/ant-design/issues/30987) */
    disabledDate?: FunctionProps;
    /** Customize cell content */
    fullCellRender?: FunctionProps;
    /** Whether to display in full-screen */
    fullscreen?: boolean;
    /** Render custom header in panel */
    headerRender?: FunctionProps;
    /** The calendar's locale */
    locale?: Record<string, JSONValue>;
    /** The display mode of the calendar */
    mode?: "month" | "year";
    /** Whether to display week number */
    showWeek?: boolean;
    /** ISO date string. */
    defaultValue?: string | null;
    /** ISO date string. */
    value?: string | null;
    /** Inclusive ISO date range. */
    validRange?: string[];
    /** Source reported by Calendar onSelect. */
    selectSource?: "year" | "month" | "date" | "customize";
}
