import "./VideoPlayer.css";
import { I18nProvider } from "@videojs/react/i18n";
import { Video, VideoPlayer as ReactVideoPlayer, VideoSkin } from "@videojs/react/video";
import "@videojs/react/video/skin.css";
import { theme } from "antd";
import React from "react";
import type { VideoPlayerProps } from "props/extensions/VideoPlayer";
import { getLoadingState } from "utils/dash3";
import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";
import { HLS_MIME_TYPE, resolveVideoSourceType } from "./videoSource";

const HlsMedia = React.lazy(() => import(/* webpackChunkName: "async-video-hls" */ "./VideoHls"));

const VideoPlayer = ({
    sourceType = "auto",
    sourceKey,
    poster,
    tracks,
    controls = true,
    autoplay = false,
    loop = false,
    preload = "metadata",
    src: mediaUrl,
    events,
    eventData: _eventData,
    id,
    className,
    style,
    tabIndex,
    role,
    dir,
    lang,
    hidden,
    loading_state,
    setProps,
    ...rest
}: VideoPlayerProps) => {
    void _eventData;
    const { token } = theme.useToken();
    const mediaLocale = useMediaLocale(lang);
    const src = mediaUrl ?? "";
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
        if (mode === "unsupported") reportError(unsupportedMessage);
    }, [mode, src, sourceKey, reportError]);
    const attributes = Object.fromEntries(
        Object.entries(rest).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );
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
        playsInline: true,
        ...Object.fromEntries(
            Object.entries(bridge.handlers).map(([name, handler]) => [
                name,
                (event: React.SyntheticEvent<HTMLVideoElement>) => {
                    if (isCurrentMedia(event.currentTarget)) handler();
                },
            ])
        ),
        children: (tracks ?? []).map((track) => (
            <track
                key={`${track.srcLang}:${track.src}`}
                kind="subtitles"
                src={track.src}
                srcLang={track.srcLang}
                label={track.label}
                default={track.default}
            />
        )),
    };
    const media = useHlsEngine ? (
        <HlsMedia {...mediaProps} mediaRefCallback={bridge.setMedia} />
    ) : (
        <Video {...mediaProps} ref={bridge.setMedia} />
    );

    return (
        <div
            {...attributes}
            id={id}
            className={className}
            style={{ width: "100%", ...style }}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {mode === "unsupported" && (
                <span role="status">
                    {mediaLocale.toLowerCase().startsWith("zh")
                        ? "不支持 MPEG-DASH，请使用视频文件或 HLS 播放列表。"
                        : unsupportedMessage}
                </span>
            )}
            {src && mode !== "unsupported" && (
                <I18nProvider locale={mediaLocale}>
                    <ReactVideoPlayer key={JSON.stringify([mode, sourceKey, src])}>
                        <VideoSkin
                            className={controls ? undefined : "dac-video-no-controls"}
                            {...(!controls && { inert: "" })}
                            style={
                                {
                                    width: "100%",
                                    aspectRatio: "16 / 9",
                                    "--media-accent-color": token.colorPrimary,
                                    "--media-border": token.colorBorder,
                                    "--media-font-family": token.fontFamily,
                                } as React.CSSProperties
                            }
                        >
                            <React.Suspense fallback={<div style={{ aspectRatio: "16 / 9" }} />}>
                                {media}
                            </React.Suspense>
                        </VideoSkin>
                    </ReactVideoPlayer>
                </I18nProvider>
            )}
        </div>
    );
};

export default VideoPlayer;
