import type { DashBaseProps } from "props/shared/dash";

export interface MediaQueryProps extends DashBaseProps {
    /** Single CSS media query. Takes precedence if both query and queries are provided. */
    query?: string;
    /** Named CSS media queries. Results are returned under the same keys. */
    queries?: Record<string, string>;
    /** Pause observation, keeping the last published result. */
    disabled?: boolean;
    /** Single query result, or null before measurement or when using named queries. Read-only. */
    matches?: boolean | null;
    /** Named query results, or null before measurement or when using a single query. Read-only. */
    results?: Record<string, boolean> | null;
}
