import type React from "react";
import type { DashBaseProps, DashStyle } from "props/shared/dash";
import type {
    AudioControlsProps,
    AudioPlayButtonProps,
    AudioSkipButtonProps,
    AudioTimelineProps,
    AudioTimeDisplayProps,
    AudioMuteButtonProps,
    AudioVolumeSliderProps,
    AudioSpeedControlProps,
} from "./Audio";
import type { MediaBaseProps } from "./media";

export interface VideoTextTrack {
    /** WebVTT subtitle URL. */
    src: string;
    /** Text track kind. Defaults to subtitles. */
    kind?: "captions" | "subtitles";
    /** Subtitle language. */
    srcLang: string;
    /** User-facing subtitle label. */
    label: string;
    /** Whether this track is initially selected. */
    default?: boolean;
}

export interface VideoProps extends MediaBaseProps {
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

    /** Custom layout replacing the default player controls. */
    children?: React.ReactNode;
    /** Alternative files in order of preference. src is the last fallback. */
    sources?: { src: string; type?: string; sourceType?: "auto" | "native" | "hls" }[];
    /** Player appearance and control bar position. Defaults to overlay. */
    variant?: "overlay" | "floating" | "outlined" | "borderless";
    /** Control size inherited from ConfigProvider. */
    size?: "small" | "middle" | "large";
    /** Playback accent color. */
    color?: string;
    /** Frame aspect ratio. Defaults to 16 / 9. */
    aspectRatio?: number | string;
    /** How to fit the image into the video frame. */
    objectFit?: "contain" | "cover" | "fill" | "none" | "scale-down";
    /** Position of the image in the video frame. */
    objectPosition?: string;
    /** Disable user interactions. */
    disabled?: boolean;
    /** Request inline playback on mobile. Defaults to true. */
    playsInline?: boolean;
    /** Cross-origin media policy. */
    crossOrigin?: "anonymous" | "use-credentials";
    /** Cover the positioned parent. Defaults to muted looping playback with no controls. */
    asBackground?: boolean;
    /** Enable focused keyboard shortcuts or override individual bindings. */
    shortcuts?:
        | boolean
        | {
              togglePlay?: string | string[] | false;
              toggleMute?: string | string[] | false;
              toggleFullscreen?: string | string[] | false;
              togglePiP?: string | string[] | false;
              toggleCaptions?: string | string[] | false;
              seekForward?: string | string[] | false;
              seekBackward?: string | string[] | false;
              skipForward?: string | string[] | false;
              skipBackward?: string | string[] | false;
              volumeUp?: string | string[] | false;
              volumeDown?: string | string[] | false;
              start?: string | string[] | false;
              end?: string | string[] | false;
          };
    /** Hide overlaid controls during playback. */
    autoHide?: boolean;
    /** Inactivity delay in milliseconds. Defaults to 3000. */
    autoHideDelay?: number;
    /** Toggle playback by clicking the video. */
    clickToPlay?: boolean;
    /** Toggle fullscreen by double-clicking the video. */
    doubleClickFullscreen?: boolean;
    /** Allow fullscreen controls. */
    allowFullscreen?: boolean;
    /** Allow picture-in-picture controls. */
    allowPiP?: boolean;
    /** Selected WebVTT language. Use an empty string to disable captions. */
    captionLanguage?: string;
    /** Whether this player is fullscreen. Read-only. */
    fullscreen?: boolean;
    /** Whether the video is in picture-in-picture mode. Read-only. */
    pictureInPicture?: boolean;
    /** Whether playback is waiting for data. Read-only. */
    buffering?: boolean;
    /** Intrinsic width of the video in pixels. Read-only. */
    videoWidth?: number;
    /** Intrinsic height of the video in pixels. Read-only. */
    videoHeight?: number;
    /** Semantic inline styles. */
    styles?: {
        root?: DashStyle;
        viewport?: DashStyle;
        video?: DashStyle;
        captions?: DashStyle;
        controls?: DashStyle;
        playButton?: DashStyle;
        skipButton?: DashStyle;
        timeline?: DashStyle;
        timeDisplay?: DashStyle;
        muteButton?: DashStyle;
        volumeSlider?: DashStyle;
        speedControl?: DashStyle;
        captionsButton?: DashStyle;
        fullscreenButton?: DashStyle;
        pipButton?: DashStyle;
        overlay?: DashStyle;
        poster?: DashStyle;
        loading?: DashStyle;
    };
    /** Semantic class names. */
    classNames?: {
        root?: string;
        viewport?: string;
        video?: string;
        captions?: string;
        controls?: string;
        playButton?: string;
        skipButton?: string;
        timeline?: string;
        timeDisplay?: string;
        muteButton?: string;
        volumeSlider?: string;
        speedControl?: string;
        captionsButton?: string;
        fullscreenButton?: string;
        pipButton?: string;
        overlay?: string;
        poster?: string;
        loading?: string;
    };
}

export type VideoControlsProps = AudioControlsProps;
export type VideoPlayButtonProps = AudioPlayButtonProps;
export type VideoSkipButtonProps = AudioSkipButtonProps;
export type VideoTimelineProps = AudioTimelineProps;
export type VideoTimeDisplayProps = AudioTimeDisplayProps;
export type VideoMuteButtonProps = AudioMuteButtonProps;
export type VideoVolumeSliderProps = AudioVolumeSliderProps;
export type VideoSpeedControlProps = AudioSpeedControlProps;
interface VideoButtonProps extends DashBaseProps {
    /** Disable the control. */
    disabled?: boolean;
    /** Control size inherited from Video. */
    size?: "small" | "middle" | "large";
    /** Custom control icon. */
    icon?: React.ReactNode;
}
export interface VideoCaptionsButtonProps extends VideoButtonProps {
    /** Subtitle menu placement. */
    placement?: "topLeft" | "topRight" | "bottomLeft" | "bottomRight" | "top" | "bottom";
}
export type VideoPiPButtonProps = VideoButtonProps;
export type VideoFullscreenButtonProps = VideoButtonProps;
export interface VideoOverlayProps extends DashBaseProps {
    /** Content to display above the video. */
    children?: React.ReactNode;
    /** Position within the video frame. */
    position?: "topLeft" | "top" | "topRight" | "left" | "center" | "right" | "bottomLeft" | "bottom" | "bottomRight";
    /** When to display this overlay. */
    visibleWhen?: "always" | "playing" | "paused" | "ended" | "buffering" | "controlsVisible";
    /** Allow pointer interaction with overlay content. */
    interactive?: boolean;
    /** Inset from the video frame in pixels. */
    offset?: number;
}
export interface VideoPosterProps extends DashBaseProps {
    /** Custom cover displayed before playback starts. */
    children?: React.ReactNode;
}
export interface VideoLoadingProps extends DashBaseProps {
    /** Custom buffering indicator. */
    children?: React.ReactNode;
}
