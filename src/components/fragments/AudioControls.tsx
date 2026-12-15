import React from "react";
import { Button, Flex, Typography, theme } from "antd";
import { SoundOutlined, StepForwardOutlined, StepBackwardOutlined } from "@ant-design/icons";
import type * as P from "props/extensions/Audio";
import { type Part, usePlayer, slot } from "./mediaContext";
import {
    button,
    MediaPlayButton as AudioPlayButton,
    MediaTimeline as AudioTimeline,
    MediaTimeDisplay as AudioTimeDisplay,
    MediaMuteButton as AudioMuteButton,
    MediaVolumeSlider as AudioVolumeSlider,
    MediaSpeedControl as AudioSpeedControl,
} from "./MediaControls";
export {
    MediaPlayButton as AudioPlayButton,
    MediaSkipButton as AudioSkipButton,
    MediaTimeline as AudioTimeline,
    MediaTimeDisplay as AudioTimeDisplay,
    MediaMuteButton as AudioMuteButton,
    MediaVolumeSlider as AudioVolumeSlider,
    MediaSpeedControl as AudioSpeedControl,
} from "./MediaControls";
export function AudioControls(p: Part<P.AudioControlsProps>) {
    const a = usePlayer();
    if (!a) return null;
    const multi = a.playlist.length > 1;
    return (
        <Flex
            align={p.align ?? "center"}
            justify={p.justify}
            vertical={p.vertical}
            wrap={p.wrap ?? true}
            gap={p.gap ?? (a.size === "small" ? 4 : a.size === "large" ? 12 : 8)}
            {...slot(a, "controls", p, { minWidth: 0 })}
        >
            {p.children ?? (
                <>
                    {multi && <AudioTrackButton direction="previous" />}
                    <AudioPlayButton />
                    {multi && <AudioTrackButton />}
                    <AudioTimeline />
                    <AudioTimeDisplay />
                    <AudioMuteButton />
                    <AudioVolumeSlider />
                    <AudioSpeedControl />
                </>
            )}
        </Flex>
    );
}

export function AudioTrackButton(p: Part<P.AudioTrackButtonProps>) {
    const a = usePlayer();
    if (!a) return null;
    const prev = p.direction === "previous";
    return button(
        a,
        p,
        "trackButton",
        prev ? a.label("Previous track", "上一首") : a.label("Next track", "下一首"),
        p.icon ?? (prev ? <StepBackwardOutlined /> : <StepForwardOutlined />),
        () => a.step(p.direction ?? "next"),
        a.playlist.length < 2
    );
}

export function AudioCover(p: Part<P.AudioCoverProps>) {
    const a = usePlayer();
    const { token } = theme.useToken();
    if (!a) return null;
    const size = p.size ?? 56;
    const src = a.active?.cover ?? p.fallback;
    const props = slot(a, "cover", p, {
        width: size,
        height: size,
        objectFit: "cover",
        borderRadius: p.shape === "circle" ? "50%" : token.borderRadius,
        background: token.colorFillSecondary,
    });
    return src ? (
        <img
            {...props}
            src={src}
            alt={p.alt ?? a.active?.title ?? ""}
            onError={(e) => {
                if (p.fallback && e.currentTarget.getAttribute("src") !== p.fallback) e.currentTarget.src = p.fallback;
            }}
        />
    ) : (
        <Flex align="center" justify="center" {...props}>
            <SoundOutlined />
        </Flex>
    );
}

export function AudioTrackInfo(p: Part<P.AudioTrackInfoProps>) {
    const a = usePlayer();
    if (!a?.active) return null;
    return (
        <Flex vertical {...slot(a, "trackInfo", p, { minWidth: 0 })}>
            {p.showTitle !== false && (
                <Typography.Text strong ellipsis={p.ellipsis ?? true} {...slot(a, "title")}>
                    {a.active.title ?? a.active.id}
                </Typography.Text>
            )}
            {p.showArtist !== false && a.active.artist && (
                <Typography.Text type="secondary" ellipsis={p.ellipsis ?? true} {...slot(a, "artist")}>
                    {a.active.artist}
                </Typography.Text>
            )}
        </Flex>
    );
}

export function AudioPlaylist(p: Part<P.AudioPlaylistProps>) {
    const a = usePlayer();
    if (!a) return null;
    return (
        <Flex
            vertical
            gap={4}
            {...slot(a, "playlist", p, { marginTop: 8, maxHeight: p.maxHeight ?? 240, overflowY: "auto" })}
        >
            {a.playlist.map((t) => (
                <Button
                    key={t.id}
                    size={a.size}
                    disabled={a.disabled || p.disabled}
                    type={a.active === t ? "primary" : "text"}
                    aria-current={a.active === t ? "true" : undefined}
                    {...slot(a, "playlistItem", {}, { justifyContent: "start" })}
                    onClick={() => a.select(t.id)}
                >
                    {p.showCover !== false && t.cover && <img src={t.cover} width={20} height={20} alt="" />}
                    <span style={{ overflow: "hidden", textOverflow: "ellipsis" }}>
                        {t.title ?? t.id}
                        {p.showArtist !== false && t.artist ? " · " + t.artist : ""}
                    </span>
                </Button>
            ))}
        </Flex>
    );
}
