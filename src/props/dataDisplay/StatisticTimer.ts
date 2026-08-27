import { StatisticProps } from "./Statistic";

export interface StatisticTimerProps extends StatisticProps {
    /** Ant Design format configuration. */
    format?: string;
    /** Component type. */
    type: "countdown" | "countup";
    /** Target timestamp in milliseconds. */
    value?: string | number;
    /** Number of times the timer finished. Read-only. */
    n_finish?: number;
}
