import type { DashBaseProps, PersistenceProps } from "props/shared/dash";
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
        /** Selected subtitle language, or an empty string when disabled. */
        captionLanguage?: string;
        /** Fullscreen mode. */
        fullscreen?: boolean;
        /** Picture-in-picture mode. */
        pictureInPicture?: boolean;
        /** Error code, if provided by the browser. */
        code?: number;
        /** Safe, short error description. */
        message?: string;
    };
}

export interface MediaBaseProps extends DashBaseProps, PersistenceProps {
    /** Browser-playable media URL. An explicit audio playlist takes precedence. */
    src?: string;
    /** Play or pause the current media. Updated by player controls. Overrides autoplay. */
    playing?: boolean;
    /** Whether sound is muted. Updated by player controls. */
    muted?: boolean;
    /** Playback volume from 0 to 1. Updated by player controls. */
    volume?: number;
    /** Positive playback speed multiplier. Updated by player controls. */
    playbackRate?: number;
    /** Show player controls. Defaults to true. */
    controls?: boolean;
    /** Finite duration in seconds, or null if unknown. Read-only. */
    duration?: number | null;
    /** Whether playback reached the end. Read-only. */
    ended?: boolean;
    /** Position in seconds. Read-only; subscribe to timeupdate to receive progress. Use a seek command to jump. */
    currentTime?: number;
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
