import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CalendarProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Ant Design cellRender configuration. */
    cellRender?: FunctionProps;
    /** Ant Design disabledDate configuration. */
    disabledDate?: FunctionProps;
    /** Ant Design fullCellRender configuration. */
    fullCellRender?: FunctionProps;
    /** Ant Design fullscreen configuration. */
    fullscreen?: boolean;
    /** Ant Design headerRender configuration. */
    headerRender?: FunctionProps;
    /** Ant Design locale configuration. */
    locale?: Record<string, JSONValue>;
    /** Ant Design mode configuration. */
    mode?: "month" | "year";
    /** Ant Design showWeek configuration. */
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
