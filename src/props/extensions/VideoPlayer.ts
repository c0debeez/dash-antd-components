import type { MediaBaseProps } from "./media";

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
    /** Browser-playable video URL or HLS playlist URL. */
    src?: string;
    /** Playback mode. Defaults to auto, which recognizes .m3u8 paths. Set hls for extensionless playlists. */
    sourceType?: "auto" | "native" | "hls";
    /** Stable identity for matching commands against the active video. Defaults to src. */
    sourceKey?: string;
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
