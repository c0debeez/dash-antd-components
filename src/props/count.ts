import { DashBaseProps } from "props/dash";

export interface CountUpProps extends DashBaseProps {
    /** Final number of the animation. */
    end: number;
    /** Initial number of the animation. Defaults to 0. */
    start?: number;
    /** Animation duration in seconds. Defaults to 2. */
    duration?: number;
    /** Delay before starting in seconds. */
    delay?: number | null;
    /** Number of decimal places. Defaults to 0. */
    decimals?: number;
    /** Decimal separator. Defaults to ".". */
    decimal?: string;
    /** Thousands separator. Defaults to ",". */
    separator?: string;
    /** Text prepended to the animated number. */
    prefix?: string;
    /** Text appended to the animated number. */
    suffix?: string;
    /** Whether to animate with easing. Defaults to true. */
    useEasing?: boolean;
    /** Whether to group thousands. Defaults to true. */
    useGrouping?: boolean;
    /** Whether to use Indian digit grouping. Defaults to false. */
    useIndianSeparators?: boolean;
    /** Numeral glyph substitutions for digits 0 through 9. */
    numerals?: string[];
    /** Recreate the animation when props change. Defaults to false. */
    redraw?: boolean;
    /** Preserve the current value when the component remounts. */
    preserveValue?: boolean;
    /** Start the animation when mounted. Defaults to true. */
    startOnMount?: boolean;
    /** Start when the component enters the viewport. Defaults to true. */
    enableScrollSpy?: boolean;
    /** Delay in milliseconds before a viewport-triggered animation starts. Defaults to 0. */
    scrollSpyDelay?: number;
    /** Run a viewport-triggered animation only once. Defaults to true. */
    scrollSpyOnce?: boolean;
    /** Imperative operation requested by a Dash callback. */
    operation?: "start" | "pauseResume" | "reset" | "update" | null;
    /** New end value used by the update operation. */
    updateValue?: number;
    /** Number of animation start events. */
    n_starts?: number;
    /** Number of completed animations. */
    n_ends?: number;
    /** Number of pause or resume operations. */
    n_pause_resumes?: number;
    /** Number of reset operations. */
    n_resets?: number;
    /** Number of update operations. */
    n_updates?: number;
}

export type CountDownStatus = "idle" | "started" | "paused" | "stopped" | "completed";

export interface CountDownProps extends DashBaseProps {
    /** Target timestamp, ISO date string, or milliseconds elapsed in controlled mode. */
    date: number | string;
    /** Display days as additional hours. Defaults to false. */
    daysInHours?: boolean;
    /** Minimum digits used for hours, minutes, and seconds. Defaults to 2. */
    zeroPadTime?: number;
    /** Minimum digits used for days. Defaults to 2. */
    zeroPadDays?: number;
    /** Treat date as a remaining duration instead of a target timestamp. */
    controlled?: boolean;
    /** Timer interval in milliseconds. Defaults to 1000. */
    intervalDelay?: number;
    /** Timer precision in milliseconds. Defaults to 0. */
    precision?: number;
    /** Start automatically when mounted. Defaults to true. */
    autoStart?: boolean;
    /** Continue counting after the target is reached. Defaults to false. */
    overtime?: boolean;
    /** Display format using D, DD, H, HH, m, mm, s, ss, S, SS, or SSS tokens. */
    format?: string;
    /** Content shown after completion when overtime is disabled. */
    completedContent?: string;
    /** Whether to send every timer tick to Dash. Defaults to false to avoid frequent requests. */
    emitTicks?: boolean;
    /** Imperative operation requested by a Dash callback. */
    operation?: "start" | "pause" | "stop" | null;
    /** Current lifecycle status. */
    status?: CountDownStatus;
    /** Remaining time in milliseconds from the latest emitted lifecycle event. */
    total?: number;
    /** Remaining whole days from the latest emitted lifecycle event. */
    days?: number;
    /** Remaining hours from the latest emitted lifecycle event. */
    hours?: number;
    /** Remaining minutes from the latest emitted lifecycle event. */
    minutes?: number;
    /** Remaining seconds from the latest emitted lifecycle event. */
    seconds?: number;
    /** Remaining milliseconds from the latest emitted lifecycle event. */
    milliseconds?: number;
    /** Whether the countdown has completed. */
    completed?: boolean;
    /** Number of start events. */
    n_starts?: number;
    /** Number of pause events. */
    n_pauses?: number;
    /** Number of stop events. */
    n_stops?: number;
    /** Number of tick events sent to Dash when emitTicks is true. */
    n_ticks?: number;
    /** Number of completion events. */
    n_completes?: number;
}
