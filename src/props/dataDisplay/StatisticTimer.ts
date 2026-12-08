import { FunctionProps } from "props/shared/common";
import { StatisticProps } from "./Statistic";

export interface StatisticTimerProps extends StatisticProps {
    /** Format as dayjs */
    format?: string;
    /** Component type. */
    type: "countdown" | "countup";
    /** Target timestamp in milliseconds. */
    value?: string | number;
    /** Number of times the timer finished. Read-only. */
    n_finish?: number;
    /** Named browser function called with the elapsed or remaining milliseconds on each tick. */
    onChange?: FunctionProps;
}
