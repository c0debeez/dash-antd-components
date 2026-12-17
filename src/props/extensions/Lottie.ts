import { DashBaseProps } from "props/shared/dash";

export type LottieStatus = "loading" | "playing" | "paused" | "stopped" | "frozen" | "error";
export type LottieSeekTarget = number | Record<string, number | string>;
export type LottieSegments = number[] | number[][] | { marker: string };

export interface LottieProps extends DashBaseProps {
    /** Parsed Lottie animation JSON or a URL/path to a Lottie JSON document. */
    src: string | Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether playback starts after loading. Defaults to true. */
    autoplay?: boolean;
    /** False disables looping, true loops forever, and a number sets the repeat count. Defaults to true. */
    loop?: boolean | number;
    /** Playback speed multiplier. Defaults to 1. */
    speed?: number;
    /** Playback direction. Defaults to forward. */
    direction?: "forward" | "reverse";
    /** SVG settings for the lightweight Lottie renderer, including sizing and accessible labels. */
    rendererSettings?: {
        imagePreserveAspectRatio?: string;
        className?: string;
        title?: string;
        description?: string;
        preserveAspectRatio?: string;
        progressiveLoad?: boolean;
        hideOnTransparent?: boolean;
        viewBoxOnly?: boolean;
        viewBoxSize?: string;
        focusable?: boolean;
        filterSize?: { width: string; height: string; x: string; y: string };
    };
    /** Initial playable frame range as [start, end]. */
    segment?: number[];
    /** Base URL for external image assets referenced by the animation. */
    assetsPath?: string;
    /** Imperative command requested by a Dash callback. Reset to null after handling. */
    operation?: "play" | "pause" | "stop" | "reload" | "seek" | "playSegments" | "resetSegments" | null;
    /** Position used by the seek operation: a frame number or one of frame, marker, percent, or seconds. */
    seekTarget?: LottieSeekTarget;
    /** Frame ranges or marker used by the playSegments operation. */
    segments?: LottieSegments;
    /** Queue playSegments after the current range instead of replacing it. Defaults to false. */
    queueSegments?: boolean;
    /** Current animation lifecycle state. Read-only. */
    status?: LottieStatus;
    /** Whether the current animation source is ready. Read-only. */
    ready?: boolean;
    /** Latest animation loading error, cleared when a new source begins loading. Read-only. */
    error?: string | null;
    /** Latest marker crossed during normal playback. Read-only. */
    marker?: string | null;
    /** Number of ready events. Read-only. */
    n_ready?: number;
    /** Number of play events. Read-only. */
    n_play?: number;
    /** Number of pause events. Read-only. */
    n_pause?: number;
    /** Number of stop events. Read-only. */
    n_stop?: number;
    /** Number of completed playback events. Read-only. */
    n_complete?: number;
    /** Number of completed loops. Read-only. */
    n_loop_complete?: number;
}
