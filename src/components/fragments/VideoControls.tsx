import React, { createContext, useContext } from "react";
import { createPortal } from "react-dom";
import Button from "antd/es/button";
import Dropdown from "antd/es/dropdown";
import Flex from "antd/es/flex";
import Spin from "antd/es/spin";
import {
    IconMaximize,
    IconMinimize,
    IconPictureInPicture,
    IconPictureInPictureOff,
    IconSubtitles,
    IconSubtitlesFilled,
} from "@tabler/icons-react";
import type * as P from "props/extensions/Video";
import { type Part, type CommonPlayer, slot } from "./mediaContext";
import {
    button,
    mediaIcon,
    MediaPlayButton as VideoPlayButton,
    MediaTimeline as VideoTimeline,
    MediaTimeDisplay as VideoTimeDisplay,
    MediaMuteButton as VideoMuteButton,
    MediaVolumeSlider as VideoVolumeSlider,
    MediaSpeedControl as VideoSpeedControl,
} from "./MediaControls";
export {
    MediaPlayButton as VideoPlayButton,
    MediaSkipButton as VideoSkipButton,
    MediaTimeline as VideoTimeline,
    MediaTimeDisplay as VideoTimeDisplay,
    MediaMuteButton as VideoMuteButton,
    MediaVolumeSlider as VideoVolumeSlider,
    MediaSpeedControl as VideoSpeedControl,
} from "./MediaControls";

export interface VideoState extends CommonPlayer {
    kind: "video";
    viewport: HTMLDivElement | null;
    tracks: NonNullable<P.VideoProps["tracks"]>;
    language: string;
    choose: (lang: string) => void;
    fullscreen: boolean;
    pip: boolean;
    toggleFullscreen?: () => void;
    togglePiP?: () => void;
    buffering: boolean;
    playing: boolean;
    ended: boolean;
    started: boolean;
    visible: boolean;
}
export const VideoContext = createContext<VideoState | null>(null);
export function VideoControls(p: Part<P.VideoControlsProps>) {
    const v = useContext(VideoContext);
    if (!v) return null;
    return (
        <Flex
            align={p.align ?? "center"}
            justify={p.justify}
            vertical={p.vertical}
            wrap={p.wrap ?? true}
            gap={p.gap ?? (v.size === "small" ? 4 : v.size === "large" ? 12 : 8)}
            data-media-row={(!p.vertical && p.wrap !== false) || undefined}
            {...slot(v, "controls", p, { minWidth: 0 })}
        >
            {p.children ?? (
                <>
                    <VideoPlayButton />
                    <VideoTimeline />
                    <VideoTimeDisplay />
                    <div className="dac-media-secondary">
                        <VideoMuteButton />
                        <VideoVolumeSlider />
                        <VideoSpeedControl />
                        <VideoCaptionsButton />
                        <VideoPiPButton />
                        <VideoFullscreenButton />
                    </div>
                </>
            )}
        </Flex>
    );
}

export function VideoFullscreenButton(p: Part<P.VideoFullscreenButtonProps>) {
    const v = useContext(VideoContext);
    if (!v?.toggleFullscreen) return null;
    const title = v.fullscreen ? v.label("Exit fullscreen", "退出全屏") : v.label("Fullscreen", "全屏");
    return button(
        v,
        p,
        "fullscreenButton",
        title,
        p.icon ??
            (v.fullscreen ? (
                <IconMinimize {...mediaIcon(p.size ?? v.size)} />
            ) : (
                <IconMaximize {...mediaIcon(p.size ?? v.size)} />
            )),
        v.toggleFullscreen,
        false,
        v.fullscreen
    );
}
export function VideoPiPButton(p: Part<P.VideoPiPButtonProps>) {
    const v = useContext(VideoContext);
    if (!v?.togglePiP) return null;
    const title = v.pip ? v.label("Exit picture-in-picture", "退出画中画") : v.label("Picture-in-picture", "画中画");
    return button(
        v,
        p,
        "pipButton",
        title,
        p.icon ??
            (v.pip ? (
                <IconPictureInPictureOff {...mediaIcon(p.size ?? v.size)} />
            ) : (
                <IconPictureInPicture {...mediaIcon(p.size ?? v.size)} />
            )),
        v.togglePiP,
        false,
        v.pip
    );
}
export function VideoCaptionsButton(p: Part<P.VideoCaptionsButtonProps>) {
    const v = useContext(VideoContext);
    if (!v?.tracks.length) return null;
    const title = v.label("Captions", "字幕");
    return (
        <Dropdown
            trigger={["click"]}
            placement={p.placement ?? "topRight"}
            disabled={p.disabled || v.disabled}
            menu={{
                selectable: true,
                selectedKeys: [v.language],
                items: [
                    { key: "", label: v.label("Off", "关闭") },
                    ...v.tracks.map((t) => ({ key: t.srcLang, label: t.label })),
                ],
                onClick: ({ key }) => v.choose(key),
            }}
        >
            <Button
                {...slot(v, "captionsButton", p)}
                type="text"
                data-media-control="true"
                data-media-size={p.size ?? v.size}
                size={p.size ?? v.size}
                aria-label={title}
                title={title}
                disabled={p.disabled || v.disabled}
                icon={
                    p.icon ??
                    (v.language ? (
                        <IconSubtitlesFilled {...mediaIcon(p.size ?? v.size)} />
                    ) : (
                        <IconSubtitles {...mediaIcon(p.size ?? v.size)} />
                    ))
                }
            />
        </Dropdown>
    );
}

export function VideoOverlay(p: Part<P.VideoOverlayProps>) {
    const v = useContext(VideoContext);
    if (!v?.viewport) return null;
    const show = {
        always: true,
        playing: v.playing,
        paused: !v.playing && !v.ended,
        ended: v.ended,
        buffering: v.buffering,
        controlsVisible: v.visible,
    };
    if (!show[p.visibleWhen ?? "always"]) return null;
    const pos = (p.position ?? "center").toLowerCase();
    return createPortal(
        <div
            {...slot(v, "overlay", p, {
                position: "absolute",
                inset: p.offset ?? 12,
                display: "flex",
                alignItems: pos.startsWith("top") ? "flex-start" : pos.startsWith("bottom") ? "flex-end" : "center",
                justifyContent: pos.endsWith("left") ? "flex-start" : pos.endsWith("right") ? "flex-end" : "center",
                pointerEvents: "none",
            })}
        >
            <div style={{ pointerEvents: p.interactive && !v.disabled ? "auto" : "none" }}>{p.children}</div>
        </div>,
        v.viewport
    );
}
export function VideoLoading(p: Part<P.VideoLoadingProps>) {
    const v = useContext(VideoContext);
    return v?.viewport && v.buffering
        ? createPortal(
              <div
                  {...slot(v, "loading", p, {
                      position: "absolute",
                      inset: 0,
                      display: "grid",
                      placeItems: "center",
                      pointerEvents: "none",
                  })}
              >
                  {p.children ?? <Spin />}
              </div>,
              v.viewport
          )
        : null;
}
export function VideoPoster(p: Part<P.VideoPosterProps>) {
    const v = useContext(VideoContext);
    return v?.viewport && !v.started
        ? createPortal(
              <div
                  {...slot(v, "poster", p, {
                      position: "absolute",
                      inset: 0,
                      display: "grid",
                      placeItems: "center",
                      pointerEvents: "none",
                  })}
              >
                  {p.children}
              </div>,
              v.viewport
          )
        : null;
}
