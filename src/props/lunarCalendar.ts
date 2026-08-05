import { DataDisplayBaseProps } from "props/dataDisplay";
import { PersistenceProps } from "props/dash";

/** Properties for the lunar calendar extension. */
export interface LunarCalendarProps extends DataDisplayBaseProps, PersistenceProps {
    /** Whether the calendar fills its container. Defaults to false. */
    fullscreen?: boolean;
    /** Controlled calendar panel mode. */
    mode?: "month" | "year";
    /** ISO date used before the component becomes controlled. */
    defaultValue?: string | null;
    /** Controlled ISO date string. */
    value?: string | null;
    /** Inclusive ISO date range. */
    validRange?: string[];
    /** Source reported by Calendar onSelect. */
    selectSource?: "year" | "month" | "date" | "customize";
    /** Number of value change events. */
    n_changes?: number;
    /** Number of panel change events. */
    n_panel_changes?: number;
    /** Number of date selection events. */
    n_selects?: number;
}
