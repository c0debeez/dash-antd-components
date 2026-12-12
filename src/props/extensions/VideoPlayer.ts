import type { MediaBaseProps } from "./media";

export interface VideoSource {
    /** Media URL. */
    src: string;
    /** Explicit media engine. MP4 also accepts other browser-playable file formats. */
    type: "mp4" | "hls" | "dash";
    /** Stable identity for matching commands against the active source. Defaults to src. */
    key?: string;
}

export interface VideoTextTrack {
    /** WebVTT subtitle URL. */
    src: string;
    /** Subtitle language. */
    srcLang: string;
    /** User-facing subtitle label. */
    label: string;
    /** Whether this track is initially selected. */
    default?: boolean;
}

export interface VideoPlayerProps extends MediaBaseProps {
    /** Video URL and playback engine. */
    source?: VideoSource;
    /** Optional one-shot operation. Playlist commands are audio-only. */
    command?: {
        seq: number;
        action: "play" | "pause" | "seek" | "setVolume";
        value?: number;
        sourceKey?: string;
    };
    /** Poster image URL. */
    poster?: string;
    /** WebVTT subtitle tracks. */
    tracks?: VideoTextTrack[];
}
