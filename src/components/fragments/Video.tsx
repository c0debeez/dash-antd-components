import { I18nProvider } from "@videojs/react/i18n";
import { Video as Media, VideoPlayer as ReactVideoPlayer } from "@videojs/react/video";
import { ConfigProvider, theme } from "antd";
import React, { useState, useEffect, useRef } from "react";
import type { VideoProps } from "props/extensions/Video";
import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";
import { mediaAccent, MediaContext, slot } from "./mediaContext";
import { VideoContext, VideoControls, VideoLoading, type VideoState } from "./VideoControls";
import { handleVideoKey, useCaptions, useVideoStatus } from "./videoHooks";
export * from "./VideoControls";
import { HLS_MIME_TYPE, resolveVideoSourceType } from "./videoSource";

const HlsMedia = React.lazy(() => import(/* webpackChunkName: "async-video-hls" */ "./VideoHls"));

export function Video(p: VideoProps) {
    const {
        lang,
        poster,
        tracks,
        sourceKey,
        events,
        setProps,
        asBackground: bg = false,
        variant = "overlay",
        loop = bg,
        preload = "metadata",
        autoplay = bg && !window.matchMedia("(prefers-reduced-motion: reduce)").matches,
        controls = !bg,
        children,
    } = p;
    const { token } = theme.useToken();
    const { componentSize, componentDisabled } = ConfigProvider.useConfig();
    const mediaLocale = useMediaLocale(lang);
    const candidates = React.useMemo(() => {
        const probe = document.createElement("video");
        const list = (p.sources ?? []).filter(
            (s) =>
                s.src && (!s.type || resolveVideoSourceType(s.src, s.sourceType) === "hls" || probe.canPlayType(s.type))
        );
        if (p.src) list.push({ src: p.src, sourceType: p.sourceType });
        return list;
    }, [p.sources, p.src, p.sourceType]);
    const identity = JSON.stringify([sourceKey, candidates]);
    const [fallback, advance] = useState({ key: "", index: 0 });
    const index = identity === fallback.key ? fallback.index : 0;
    const { src = "", sourceType } = candidates[index] ?? {};
    const rest = { ...p, muted: p.muted ?? (bg ? true : undefined) };
    const mode = resolveVideoSourceType(src, sourceType);
    const nativeHls = React.useMemo(
        () =>
            mode === "hls" &&
            typeof document !== "undefined" &&
            Boolean(document.createElement("video").canPlayType(HLS_MIME_TYPE)),
        [mode]
    );
    const useHlsEngine = mode === "hls" && !nativeHls;
    const bridge = useMediaBridge({
        source: "video",
        sourceKey: sourceKey ?? src,
        player: rest,
        events,
        setProps,
        waitForMetadata: useHlsEngine,
    });
    const unsupportedMessage = "MPEG-DASH is not supported. Use a video file or HLS playlist.";
    const { reportError, isCurrentMedia } = bridge;
    React.useEffect(() => {
        if (mode === "unsupported") {
            if (index + 1 < candidates.length) advance({ key: identity, index: index + 1 });
            else reportError(unsupportedMessage);
        }
    }, [mode, src, sourceKey, reportError, identity, index, candidates.length]);

    const root = useRef<HTMLDivElement>(null);
    const [viewport, setViewport] = useState<HTMLDivElement | null>(null);
    const m = bridge.element as HTMLVideoElement | null;
    const status = useVideoStatus(m, root, p, bridge.publish);
    const language = p.captionLanguage ?? tracks?.find((t) => t.default)?.srcLang ?? "";
    const caption = useCaptions(m, language, status.pip, tracks);
    const overlay = variant === "overlay" || variant === "floating";
    const disabled = p.disabled ?? componentDisabled ?? false;
    const [idle, setIdle] = useState(false);
    const [focused, focus] = useState(false);
    const hide = overlay && status.playing && !status.buffering && !focused && p.autoHide !== false;
    const timer = useRef<number>();
    const wake = React.useCallback(() => {
        window.clearTimeout(timer.current);
        setIdle(false);
        if (hide) timer.current = window.setTimeout(() => setIdle(true), p.autoHideDelay ?? 3000);
    }, [hide, p.autoHideDelay]);
    useEffect(() => {
        wake();
        return () => window.clearTimeout(timer.current);
    }, [wake, m]);
    const visible = !hide || !idle;
    const click = useRef<number>();
    useEffect(() => () => window.clearTimeout(click.current), [m, disabled]);
    const play = () => {
        if (!m || disabled) return;
        if (m.paused)
            void m.play().catch((e) => {
                if (e.name !== "AbortError" && isCurrentMedia(m)) reportError("Playback unavailable");
            });
        else m.pause();
    };
    const player: VideoState = {
        kind: "video",
        media: m,
        viewport,
        tracks: tracks ?? [],
        language,
        visible,
        ...status,
        choose: (captionLanguage) => {
            if (captionLanguage !== language) {
                setProps({ captionLanguage });
                bridge.publish("captionchange", { captionLanguage });
            }
        },
        toggleFullscreen:
            p.allowFullscreen !== false && document.fullscreenEnabled
                ? () => {
                      const el = root.current;
                      if (el)
                          void (
                              document.fullscreenElement === el ? document.exitFullscreen() : el.requestFullscreen()
                          ).catch(() => reportError("Fullscreen unavailable"));
                  }
                : undefined,
        togglePiP:
            p.allowPiP !== false && document.pictureInPictureEnabled && m?.requestPictureInPicture
                ? () => {
                      void (
                          document.pictureInPictureElement === m
                              ? document.exitPictureInPicture()
                              : m.requestPictureInPicture()
                      ).catch(() => reportError("Picture-in-picture unavailable"));
                  }
                : undefined,
        fail: reportError,
        label: (en, zh) => (mediaLocale.startsWith("zh") ? zh : en),
        color: p.color ?? mediaAccent,
        size: p.size ?? (componentSize === "medium" ? "middle" : componentSize) ?? "middle",
        disabled,
        styles: p.styles,
        classNames: p.classNames,
    };
    const autoPlay = rest.playing == null && autoplay;
    const command = rest.command;
    const needsMetadata =
        autoPlay ||
        rest.playing ||
        (command &&
            command.seq > (rest.commandResult?.seq ?? -1) &&
            (!command.sourceKey || command.sourceKey === (sourceKey ?? src)) &&
            (command.action === "play" || command.action === "seek"));
    const mediaProps = {
        "data-dac-video": true,
        src,
        poster,
        autoPlay,
        loop,
        preload: useHlsEngine && needsMetadata && preload === "none" ? ("metadata" as const) : preload,
        playsInline: p.playsInline ?? true,
        crossOrigin: p.crossOrigin,
        muted: rest.muted,
        disablePictureInPicture: p.allowPiP === false,
        ...slot(
            player,
            "video",
            {},
            {
                display: "block",
                width: "100%",
                height: "100%",
                objectFit: p.objectFit ?? (bg ? "cover" : "contain"),
                objectPosition: p.objectPosition,
            }
        ),
        onClick: () => {
            if (disabled || bg || p.clickToPlay === false) return;
            if (!player.toggleFullscreen || p.doubleClickFullscreen === false) play();
            else {
                window.clearTimeout(click.current);
                click.current = window.setTimeout(play, 240);
            }
        },
        onDoubleClick: () => {
            if (disabled || bg || p.doubleClickFullscreen === false) return;
            window.clearTimeout(click.current);
            player.toggleFullscreen?.();
        },
        ...Object.fromEntries(
            Object.entries(bridge.handlers).map(([name, handler]) => [
                name,
                (event: React.SyntheticEvent<HTMLVideoElement>) => {
                    if (!isCurrentMedia(event.currentTarget) || event.target !== event.currentTarget) return;
                    if (name === "onError" && index + 1 < candidates.length) {
                        advance({ key: identity, index: index + 1 });
                        return;
                    }
                    handler();
                },
            ])
        ),
        children: (tracks ?? []).map((track) => (
            <track
                key={`${track.srcLang}:${track.src}`}
                kind={track.kind ?? "subtitles"}
                src={track.src}
                srcLang={track.srcLang}
                label={track.label}
                default={track.srcLang === language}
            />
        )),
    };
    const media = useHlsEngine ? (
        <HlsMedia {...mediaProps} mediaRefCallback={bridge.setMedia} />
    ) : (
        <Media {...mediaProps} ref={bridge.setMedia} />
    );

    const bar = useRef<HTMLDivElement>(null);
    const [bottom, setBottom] = useState(0);
    useEffect(() => {
        const el = bar.current;
        if (!el || !overlay) return;
        const ro = new ResizeObserver(() => setBottom(el.offsetHeight));
        ro.observe(el);
        return () => ro.disconnect();
    }, [overlay, children, controls]);
    const layout =
        children ??
        (controls ? (
            <>
                <VideoControls />
                <VideoLoading />
            </>
        ) : null);
    return (
        <div
            {...slot(player, "root", p, {
                position: bg ? "absolute" : "relative",
                inset: bg ? 0 : undefined,
                width: "100%",
                height: bg ? "100%" : undefined,
                pointerEvents: bg ? "none" : undefined,
                display: p.hidden ? "none" : "flex",
                flexDirection: "column",
                overflow: "hidden",
                fontFamily: token.fontFamily,
                color: token.colorText,
                border: variant === "outlined" ? "1px solid " + token.colorBorderSecondary : undefined,
                borderRadius: bg || status.fullscreen ? 0 : token.borderRadiusLG,
                background: variant === "outlined" ? token.colorBgContainer : "transparent",
            })}
            ref={root}
            tabIndex={p.tabIndex ?? (bg || disabled ? -1 : 0)}
            onPointerMove={wake}
            onPointerDown={wake}
            onKeyDown={(e) => {
                wake();
                if (!bg) handleVideoKey(e, player, p.shortcuts, play);
            }}
        >
            <I18nProvider locale={mediaLocale}>
                <MediaContext.Provider value={player}>
                    <VideoContext.Provider value={player}>
                        <div
                            ref={setViewport}
                            {...slot(
                                player,
                                "viewport",
                                {},
                                {
                                    position: "relative",
                                    background: "#000",
                                    width: "100%",
                                    aspectRatio: bg || status.fullscreen ? undefined : (p.aspectRatio ?? "16 / 9"),
                                    flex: bg || status.fullscreen ? "1 1 0" : undefined,
                                    minHeight: 0,
                                    overflow: "hidden",
                                    color: "#fff",
                                }
                            )}
                        >
                            {mode === "unsupported" ? (
                                <span role="status">
                                    {player.label(
                                        unsupportedMessage,
                                        "不支持 MPEG-DASH，请使用视频文件或 HLS 播放列表。"
                                    )}
                                </span>
                            ) : (
                                src && (
                                    <ReactVideoPlayer key={JSON.stringify([mode, sourceKey, src])}>
                                        <React.Suspense fallback={null}>{media}</React.Suspense>
                                    </ReactVideoPlayer>
                                )
                            )}
                            {caption && (
                                <div
                                    {...slot(
                                        player,
                                        "captions",
                                        {},
                                        {
                                            position: "absolute",
                                            bottom: 12 + (overlay && visible ? bottom : 0),
                                            left: "50%",
                                            transform: "translateX(-50%)",
                                            width: "max-content",
                                            maxWidth: "90%",
                                            textAlign: "center",
                                            whiteSpace: "pre-line",
                                            background: "rgba(0,0,0,.78)",
                                            padding: "2px 8px",
                                            pointerEvents: "none",
                                        }
                                    )}
                                >
                                    {caption}
                                </div>
                            )}
                        </div>
                        {layout && (
                            <ConfigProvider
                                theme={
                                    overlay || p.color
                                        ? {
                                              ...(overlay && { algorithm: theme.darkAlgorithm }),
                                              ...(p.color && { token: { colorPrimary: p.color } }),
                                          }
                                        : undefined
                                }
                                getPopupContainer={() => root.current ?? document.body}
                            >
                                <div
                                    ref={bar}
                                    data-media-overlay={overlay || undefined}
                                    onFocus={() => {
                                        focus(true);
                                        wake();
                                    }}
                                    onBlur={() => focus(false)}
                                    style={{
                                        position: overlay ? "absolute" : "relative",
                                        bottom: 0,
                                        left: 0,
                                        right: 0,
                                        padding: variant === "overlay" ? "24px 12px 10px" : token.paddingXS,
                                        opacity: visible ? 1 : 0,
                                        pointerEvents: visible ? "auto" : "none",
                                        transition: "opacity .18s",
                                        color: overlay ? "#fff" : token.colorText,
                                        background:
                                            variant === "floating"
                                                ? "rgba(18,18,18,.91)"
                                                : overlay
                                                  ? "linear-gradient(transparent,rgba(0,0,0,.8) 55%)"
                                                  : token.colorBgContainer,
                                        margin: variant === "floating" ? 8 : 0,
                                        borderRadius: variant === "floating" ? token.borderRadius : 0,
                                    }}
                                >
                                    {layout}
                                </div>
                            </ConfigProvider>
                        )}
                    </VideoContext.Provider>
                </MediaContext.Provider>
            </I18nProvider>
        </div>
    );
}
