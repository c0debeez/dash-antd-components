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

const HlsMedia = React.lazy(() => import(/* webpackChunkName: "async-video-hls" */ "./VideoHls"));
const DashMedia = React.lazy(() => import(/* webpackChunkName: "async-video-dash" */ "./VideoDash"));

const VideoPlayer = ({
    source: explicitSource,
    poster,
    tracks,
    controls = true,
    autoplay = false,
    loop = false,
    preload = "metadata",
    src,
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
    const source = explicitSource ?? { src: src ?? "", type: "mp4" };
    const bridge = useMediaBridge({
        source: "video",
        sourceKey: source.key ?? source.src,
        player: rest,
        events,
        setProps,
    });
    const attributes = Object.fromEntries(
        Object.entries(rest).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );
    const mediaProps = {
        "data-dac-video": true,
        src: source.src,
        poster,
        autoPlay: rest.playing == null && autoplay,
        loop,
        preload,
        playsInline: true,
        ...bridge.handlers,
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
    const media =
        source.type === "hls" ? (
            <HlsMedia {...mediaProps} mediaRefCallback={bridge.setMedia} />
        ) : source.type === "dash" ? (
            <DashMedia {...mediaProps} mediaRefCallback={bridge.setMedia} />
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
            {source.src && (
                <I18nProvider locale={mediaLocale}>
                    <ReactVideoPlayer key={JSON.stringify([source.type, source.key, source.src])}>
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
