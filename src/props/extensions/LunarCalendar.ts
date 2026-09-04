import { DataDisplayBaseProps } from "props/dataDisplay/common";
import { SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";

/** Properties for the lunar calendar extension. */
export interface LunarCalendarProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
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
}
