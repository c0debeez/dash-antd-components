import type React from "react";
import type { DashBaseProps, DashStyle } from "props/shared/dash";
import type { MediaBaseProps } from "./media";

export interface AudioTrack {
    /** Stable ID used to select this track. */
    id: string;
    /** Audio URL. */
    src: string;
    /** Display title. */
    title?: string;
    /** Display artist. */
    artist?: string;
    /** Artwork URL. */
    cover?: string;
    /** URL of a JSON array of normalized peak amplitudes for this track. */
    peaksUrl?: string;
}

export interface AudioProps extends MediaBaseProps {
    /** Audio playlist. Overrides src when nonempty. */
    playlist?: AudioTrack[];
    /** Active playlist ID. Updated on track changes. Overrides initialTrackId. */
    trackId?: string;
    /** Show track buttons for playlists with multiple entries. Defaults to true. */
    showPlaylist?: boolean;
    /** Initial track ID; defaults to the first playlist item. */
    initialTrackId?: string;
    /** Continue to the next track on end. Defaults to true only for repeat="all". */
    autoAdvance?: boolean;
    /** Repeat a single track or the playlist. Overrides loop when specified. */
    repeat?: "none" | "one" | "all";
    /** Use a shuffled playback order without changing the displayed playlist. */
    shuffle?: boolean;
    /** Register system playback controls while this player owns the media session. */
    mediaSession?: boolean;

    /** Replace the default controls and playlist with a custom layout. */
    children?: React.ReactNode;
    /** Alternative files in preference order. A playlist takes precedence. */
    sources?: { src: string; type?: string }[];
    /** Appearance of the player container. */
    variant?: "outlined" | "filled" | "borderless" | "floating";
    /** Control size, inherited from ConfigProvider by default. */
    size?: "small" | "middle" | "large";
    /** Accent color for playback controls and visualizations. */
    color?: string;
    /** Disable user interactions without stopping playback. */
    disabled?: boolean;
    /** CORS mode for remote media. */
    crossOrigin?: "anonymous" | "use-credentials";
    /** Inline styles keyed by semantic part. */
    styles?: {
        root?: DashStyle;
        title?: DashStyle;
        artist?: DashStyle;
        playlistItem?: DashStyle;
        controls?: DashStyle;
        playButton?: DashStyle;
        skipButton?: DashStyle;
        trackButton?: DashStyle;
        timeline?: DashStyle;
        timeDisplay?: DashStyle;
        muteButton?: DashStyle;
        volumeSlider?: DashStyle;
        speedControl?: DashStyle;
        cover?: DashStyle;
        trackInfo?: DashStyle;
        playlist?: DashStyle;
        waveform?: DashStyle;
        spectrum?: DashStyle;
    };
    /** Class names keyed by semantic part. */
    classNames?: {
        root?: string;
        title?: string;
        artist?: string;
        playlistItem?: string;
        controls?: string;
        playButton?: string;
        skipButton?: string;
        trackButton?: string;
        timeline?: string;
        timeDisplay?: string;
        muteButton?: string;
        volumeSlider?: string;
        speedControl?: string;
        cover?: string;
        trackInfo?: string;
        playlist?: string;
        waveform?: string;
        spectrum?: string;
    };
}
interface AudioPartProps extends DashBaseProps {
    /** Disable this control. */
    disabled?: boolean;
}
export interface AudioControlsProps extends DashBaseProps {
    /** Custom control layout; omit to render the default controls. */
    children?: React.ReactNode;
    /** Space between controls in pixels. */
    gap?: number;
    /** Cross-axis alignment. */
    align?: "start" | "center" | "end";
    /** Main-axis alignment. */
    justify?: "start" | "center" | "end" | "space-between";
    /** Allow controls to wrap on narrow screens. */
    wrap?: boolean;
    /** Use a vertical layout. */
    vertical?: boolean;
}
export interface AudioPlayButtonProps extends AudioPartProps {
    /** Control size, inherited from Audio by default. */
    size?: "small" | "middle" | "large";
    /** Button appearance. */
    type?: "primary" | "default" | "text" | "link" | "dashed";
    /** Button shape. */
    shape?: "circle" | "default" | "round";
    /** Icon for starting playback. */
    playIcon?: React.ReactNode;
    /** Icon for pausing playback. */
    pauseIcon?: React.ReactNode;
    /** Icon displayed at the end of playback. */
    replayIcon?: React.ReactNode;
}
export interface AudioSkipButtonProps extends AudioPartProps {
    /** Control size, inherited from Audio by default. */
    size?: "small" | "middle" | "large";
    /** Button appearance. */
    type?: "primary" | "default" | "text" | "link" | "dashed";
    /** Button shape. */
    shape?: "circle" | "default" | "round";
    /** Signed number of seconds to skip. Defaults to 10. */
    seconds?: number;
    /** Custom button icon. */
    icon?: React.ReactNode;
}
export interface AudioTrackButtonProps extends AudioPartProps {
    /** Control size, inherited from Audio by default. */
    size?: "small" | "middle" | "large";
    /** Button appearance. */
    type?: "primary" | "default" | "text" | "link" | "dashed";
    /** Button shape. */
    shape?: "circle" | "default" | "round";
    /** Select the previous or next track. */
    direction?: "previous" | "next";
    /** Custom button icon. */
    icon?: React.ReactNode;
}
export interface AudioTimelineProps extends AudioPartProps {
    /** Show the value while adjusting the slider. */
    showTooltip?: boolean;
    /** Display buffered progress. */
    showBuffer?: boolean;
    /** Slider increment. */
    step?: number;
}
export interface AudioTimeDisplayProps extends DashBaseProps {
    /** Time values to display. */
    mode?: "current" | "duration" | "remaining" | "both";
    /** Clock format. */
    format?: "mm:ss" | "hh:mm:ss";
    /** Text between the current time and duration. */
    separator?: string;
}
export interface AudioMuteButtonProps extends AudioPartProps {
    /** Control size, inherited from Audio by default. */
    size?: "small" | "middle" | "large";
    /** Button appearance. */
    type?: "primary" | "default" | "text" | "link" | "dashed";
    /** Button shape. */
    shape?: "circle" | "default" | "round";
    /** Icon displayed when muted. */
    mutedIcon?: React.ReactNode;
    /** Icon displayed when unmuted. */
    volumeIcon?: React.ReactNode;
}
export interface AudioVolumeSliderProps extends AudioPartProps {
    /** Use a vertical layout. */
    vertical?: boolean;
    /** Slider increment. */
    step?: number;
    /** Show the value while adjusting the slider. */
    showTooltip?: boolean;
}
export interface AudioSpeedControlProps extends AudioPartProps {
    /** Positive playback rates to offer. */
    options?: number[];
    /** Position of the playback speed menu. */
    placement?: "top" | "bottom" | "topLeft" | "bottomLeft" | "topRight" | "bottomRight";
    /** Control size, inherited from Audio by default. */
    size?: "small" | "middle" | "large";
}
export interface AudioCoverProps extends DashBaseProps {
    /** Cover size in pixels. */
    size?: number;
    /** Artwork shape. */
    shape?: "circle" | "square";
    /** Fallback cover URL. */
    fallback?: string;
    /** Alternative text for the cover. */
    alt?: string;
}
export interface AudioTrackInfoProps extends DashBaseProps {
    /** Show the track title. */
    showTitle?: boolean;
    /** Show the artist name. */
    showArtist?: boolean;
    /** Truncate overflowing text. */
    ellipsis?: boolean;
}
export interface AudioPlaylistProps extends AudioPartProps {
    /** Maximum playlist height in pixels. */
    maxHeight?: number;
    /** Show artwork in the playlist. */
    showCover?: boolean;
    /** Show the artist name. */
    showArtist?: boolean;
}
export interface AudioWaveformProps extends AudioPartProps {
    /** Canvas height in CSS pixels. */
    height?: number;
    /** Space between bars in pixels. */
    barGap?: number;
    /** Bar corner radius in pixels. */
    barRadius?: number;
    /** Drawing color. */
    color?: string;
    /** Mirror values across the horizontal center. */
    mirror?: boolean;
    /** Draw bars or a continuous line. */
    type?: "bar" | "line";
    /** Number of decoded waveform peaks. Defaults to 512. */
    samples?: number;
    /** Precomputed amplitudes from zero to one; avoids fetching and decoding audio. */
    peaks?: number[];
    /** Fetch a JSON array of peak amplitudes instead of decoding audio. Explicit peaks take priority. */
    peaksUrl?: string;
    /** Maximum duration in seconds for browser decoding. Default 600; zero disables decoding. */
    maxDecodeDuration?: number;
    /** Maximum width of each waveform bar in pixels. */
    barWidth?: number;
    /** Color of the played portion. */
    progressColor?: string;
    /** Enable pointer and keyboard seeking. */
    interactive?: boolean;
    /** Draw the current position. */
    showCursor?: boolean;
}
export interface AudioSpectrumProps extends DashBaseProps {
    /** Canvas height in CSS pixels. */
    height?: number;
    /** Space between bars in pixels. */
    barGap?: number;
    /** Bar corner radius in pixels. */
    barRadius?: number;
    /** Drawing color. */
    color?: string;
    /** Mirror values across the horizontal center. */
    mirror?: boolean;
    /** Draw bars or a continuous line. */
    type?: "bar" | "line";
    /** Number of frequency bars. Defaults to 48. */
    barCount?: number;
    /** Use a single color or a vertical gradient. */
    colorMode?: "solid" | "gradient";
    /** Ordered CSS color stops. */
    gradient?: string[];
    /** Frequency smoothing from zero to one. */
    smoothing?: number;
    /** FFT window size, a power of two from 32 to 32768. */
    fftSize?: number;
    /** Frame rate limit, up to 60. Defaults to 30. */
    fps?: number;
}
