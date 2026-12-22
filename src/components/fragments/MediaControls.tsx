import React from "react";
import Button from "antd/es/button";
import Dropdown from "antd/es/dropdown";
import Slider from "antd/es/slider";
import theme from "antd/es/theme";
import Tooltip from "antd/es/tooltip";
import {
    IconPlayerPlayFilled,
    IconPlayerPauseFilled,
    IconRotateClockwise,
    IconPlayerSkipBackFilled,
    IconPlayerSkipForwardFilled,
    IconVolume,
    IconVolume2,
    IconVolumeOff,
} from "@tabler/icons-react";
import "./MediaControls.css";
import type * as P from "props/extensions/Audio";
import {
    type Part,
    type CommonPlayer as Player,
    useMediaPlayer as usePlayer,
    slot,
    seek,
    seconds,
} from "./mediaContext";

export function mediaIcon(size: Player["size"]) {
    return { size: size === "small" ? 16 : size === "large" ? 22 : 19, stroke: 1.8, "aria-hidden": true };
}

export function button(
    a: Player,
    p: Part<P.AudioTrackButtonProps>,
    name: "playButton" | "skipButton" | "muteButton" | "trackButton" | "fullscreenButton" | "pipButton",
    title: string,
    icon: React.ReactNode,
    action: () => void,
    blocked = false,
    pressed?: boolean
) {
    const main = name === "playButton" && p.type == null;
    const type = p.type ?? (main ? "primary" : "text");
    return (
        <Tooltip title={title} mouseEnterDelay={0.4}>
            <Button
                aria-label={title}
                aria-pressed={pressed}
                data-media-control={main || type === "text" || undefined}
                data-media-size={p.size ?? a.size}
                data-media-play={main || undefined}
                {...slot(a, name, p, {})}
                disabled={blocked || p.disabled || a.disabled || !a.media}
                type={type}
                shape={p.shape ?? (main ? "circle" : undefined)}
                size={p.size ?? a.size}
                icon={icon}
                onClick={action}
            />
        </Tooltip>
    );
}

export function MediaPlayButton(p: Part<P.AudioPlayButtonProps>) {
    const a = usePlayer("play pause ended");
    if (!a) return null;
    const m = a.media;
    const size = p.size ?? a.size;
    const pixels = size === "small" ? 18 : size === "large" ? 26 : 22;
    const iconProps = { size: pixels, "aria-hidden": true, shapeRendering: "geometricPrecision" };
    return button(
        a,
        p,
        "playButton",
        m?.ended ? a.label("Replay", "重新播放") : m && !m.paused ? a.label("Pause", "暂停") : a.label("Play", "播放"),
        m?.ended
            ? (p.replayIcon ?? <IconRotateClockwise {...iconProps} />)
            : m && !m.paused
              ? (p.pauseIcon ?? <IconPlayerPauseFilled {...iconProps} />)
              : (p.playIcon ?? <IconPlayerPlayFilled {...iconProps} />),
        () => {
            if (!m) return;
            if (m.paused || m.ended)
                void m.play().catch((error) => {
                    if (error.name !== "AbortError" && m.isConnected) a.fail("Playback unavailable");
                });
            else m.pause();
        }
    );
}

export function MediaSkipButton(p: Part<P.AudioSkipButtonProps>) {
    const a = usePlayer("durationchange");
    if (!a) return null;
    const delta = p.seconds ?? 10;
    return button(
        a,
        p,
        "skipButton",
        a.label("Skip " + delta + " seconds", "跳转 " + delta + " 秒"),
        p.icon ??
            (delta < 0 ? (
                <IconPlayerSkipBackFilled {...mediaIcon(p.size ?? a.size)} />
            ) : (
                <IconPlayerSkipForwardFilled {...mediaIcon(p.size ?? a.size)} />
            )),
        () => seek(a.media, (a.media?.currentTime ?? 0) + delta),
        !Number.isFinite(a.media?.duration)
    );
}

export function MediaMuteButton(p: Part<P.AudioMuteButtonProps>) {
    const a = usePlayer("volumechange");
    if (!a) return null;
    const m = a.media;
    return button(
        a,
        p,
        "muteButton",
        m?.muted ? a.label("Unmute", "取消静音") : a.label("Mute", "静音"),
        m?.muted
            ? (p.mutedIcon ?? <IconVolumeOff {...mediaIcon(p.size ?? a.size)} />)
            : (p.volumeIcon ??
                  (m && m.volume < 0.5 ? (
                      <IconVolume2 {...mediaIcon(p.size ?? a.size)} />
                  ) : (
                      <IconVolume {...mediaIcon(p.size ?? a.size)} />
                  ))),
        () => {
            if (m) m.muted = !m.muted;
        }
    );
}

const sliderClasses = { root: "dac-media-slider", handle: "dac-media-thumb" };
function accentStyle(color: string) {
    return { "--dac-media-accent": color } as React.CSSProperties;
}

export function MediaVolumeSlider(p: Part<P.AudioVolumeSliderProps>) {
    const { token } = theme.useToken();
    const a = usePlayer("volumechange");
    if (!a) return null;
    const m = a.media;
    return (
        <div
            {...slot(
                a,
                "volumeSlider",
                p,
                p.vertical
                    ? { height: 88 }
                    : {
                          width: `var(--dac-volume-width, ${a.size === "small" ? 72 : a.size === "large" ? 110 : 90}px)`,
                          maxWidth: "100%",
                      }
            )}
        >
            <Slider
                classNames={sliderClasses}
                style={accentStyle(token.colorPrimary)}
                ariaLabelForHandle={a.label("Volume", "音量")}
                styles={{
                    track: { background: token.colorPrimary },
                    rail: { background: `var(--dac-media-rail, ${token.colorFillSecondary})` },
                }}
                vertical={p.vertical}
                disabled={!m || a.disabled || p.disabled}
                value={m?.muted ? 0 : (m?.volume ?? 1)}
                min={0}
                max={1}
                step={p.step ?? 0.01}
                tooltip={{
                    formatter: p.showTooltip === false ? null : (v) => Math.round((v ?? 0) * 100) + "%",
                }}
                onChange={(v: number) => {
                    if (m) {
                        m.volume = v;
                        m.muted = false;
                    }
                }}
            />
        </div>
    );
}

export function MediaSpeedControl(p: Part<P.AudioSpeedControlProps>) {
    const a = usePlayer("ratechange");
    if (!a) return null;
    const m = a.media;
    return (
        <Dropdown
            trigger={["click"]}
            placement={p.placement ?? "top"}
            disabled={a.disabled || p.disabled || !m}
            menu={{
                items: (p.options ?? [0.5, 0.75, 1, 1.25, 1.5, 2])
                    .filter((v) => v > 0 && Number.isFinite(v))
                    .map((v) => ({ key: String(v), label: v + "×" })),
                selectable: true,
                selectedKeys: [String(m?.playbackRate ?? 1)],
                onClick: ({ key }) => {
                    if (m)
                        try {
                            m.playbackRate = Number(key);
                        } catch {
                            a.fail("Unsupported playback rate");
                        }
                },
            }}
        >
            <Button
                data-media-control="true"
                data-media-size={p.size ?? a.size}
                type="text"
                size={p.size ?? a.size}
                aria-label={a.label("Playback speed", "播放速度")}
                {...slot(a, "speedControl", p)}
            >
                {m?.playbackRate ?? 1}×
            </Button>
        </Dropdown>
    );
}

export function MediaTimeDisplay(p: Part<P.AudioTimeDisplayProps>) {
    const a = usePlayer("timeupdate durationchange seeked");
    const { token } = theme.useToken();
    if (!a) return null;
    const now = a.media?.currentTime ?? 0;
    const duration = a.media?.duration ?? NaN;
    const format = (n: number) =>
        Number.isFinite(n)
            ? p.format
                ? seconds(n, p.format === "hh:mm:ss")
                : seconds(n).replace(/^0(?=\d:\d\d$)/, "")
            : "--:--";
    const times = {
        current: format(now),
        duration: format(duration),
        both: format(now) + (p.separator ?? " / ") + format(duration),
        remaining: "-" + format(duration - now),
    };
    return (
        <span
            {...slot(a, "timeDisplay", p, {
                whiteSpace: "nowrap",
                fontVariantNumeric: "tabular-nums",
                textAlign: "center",
                fontFamily: token.fontFamily,
                fontSize:
                    a.size === "small" ? token.fontSizeSM : a.size === "large" ? token.fontSizeLG : token.fontSize,
            })}
        >
            {times[p.mode ?? "both"]}
        </span>
    );
}

export function MediaTimeline(p: Part<P.AudioTimelineProps>) {
    const a = usePlayer("timeupdate durationchange progress seeked");
    const { token } = theme.useToken();
    if (!a) return null;
    const m = a.media;
    const duration = m && Number.isFinite(m.duration) ? m.duration : 0;
    const direction = p.dir === "rtl" ? "left" : "right";
    const bufferedColor = `var(--dac-media-buffer, ${token.colorTextQuaternary})`;
    const buffered = m?.buffered;
    const buffer = duration && buffered?.length ? (100 * buffered.end(buffered.length - 1)) / duration : 0;
    return (
        <div {...slot(a, "timeline", p, { flex: "1 1 var(--dac-timeline-basis, 76px)", minWidth: 56 })}>
            <Slider
                classNames={sliderClasses}
                style={accentStyle(token.colorPrimary)}
                ariaLabelForHandle={a.label("Seek", "播放进度")}
                disabled={!duration || a.disabled || p.disabled}
                value={m?.currentTime ?? 0}
                max={duration || 1}
                step={p.step ?? 0.1}
                styles={{
                    track: { background: token.colorPrimary },
                    rail: {
                        background:
                            p.showBuffer === false
                                ? `var(--dac-media-rail, ${token.colorFillSecondary})`
                                : `linear-gradient(to ${direction}, ${bufferedColor} ${buffer}%, var(--dac-media-rail, ${token.colorFillSecondary}) ${buffer}%)`,
                    },
                }}
                tooltip={{ formatter: p.showTooltip === false ? null : (v) => seconds(v ?? 0) }}
                onChange={(v: number) => seek(m, v)}
            />
        </div>
    );
}
