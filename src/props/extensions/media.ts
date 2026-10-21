import type { DashBaseProps } from "props/shared/dash";
import type { DashEventData, EventSubscriptions } from "props/shared/events";

/** A command is executed once for each increasing sequence number. */
export interface MediaCommand {
    /** Monotonically increasing command number for this player. */
    seq: number;
    /** Requested player operation. */
    action: "play" | "pause" | "seek" | "setVolume" | "selectTrack" | "next" | "previous";
    /** Seconds for seek, normalized volume from 0 to 1, or track ID for selectTrack. */
    value?: number | string;
    /** Optional source or track ID; a mismatch rejects stale commands. */
    sourceKey?: string;
}

export interface MediaCommandResult {
    /** Sequence number of the command that was handled. */
    seq: number;
    /** Whether the command succeeded. */
    ok: boolean;
    /** Reason for a rejected command. */
    error?: string;
}

export interface MediaEventData extends DashEventData {
    source: "audio" | "video";
    detail?: {
        /** Current playback position in seconds. */
        currentTime?: number;
        /** Media duration in seconds, if finite. */
        duration?: number;
        /** Current audio track ID, if any. */
        trackId?: string;
        /** Error code, if provided by the browser. */
        code?: number;
        /** Safe, short error description. */
        message?: string;
    };
}

export interface MediaBaseProps extends DashBaseProps {
    /** Whether playback starts automatically. Browser autoplay policies may reject it. Defaults to false. */
    autoplay?: boolean;
    /** Whether playback repeats. Defaults to false. */
    loop?: boolean;
    /** Browser preloading policy. Defaults to metadata. */
    preload?: "none" | "metadata" | "auto";
    /** Ordered command sent from a Dash callback. */
    command?: MediaCommand;
    /** Latest completed command. Read-only. */
    commandResult?: MediaCommandResult;
    /** Events to publish; by default play, pause, ended, error and audio trackchange. Subscribe to timeupdate explicitly. */
    events?: EventSubscriptions;
    /** Latest subscribed, JSON-safe player event. Read-only. */
    eventData?: MediaEventData;
}
