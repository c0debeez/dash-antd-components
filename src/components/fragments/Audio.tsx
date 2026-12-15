import { Audio as Media, AudioPlayer as ReactAudioPlayer } from "@videojs/react/audio";
import { I18nProvider } from "@videojs/react/i18n";
import { ConfigProvider, theme } from "antd";
import React, { useEffect, useCallback, useRef, useState } from "react";
import type { AudioProps } from "props/extensions/Audio";
import type { MediaCommand } from "props/extensions/media";

import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";
import { mediaAccent, MediaContext, slot, type Player, disposeAudioGraph } from "./mediaContext";
import { AudioControls, AudioPlaylist } from "./AudioControls";
export * from "./AudioControls";

// Keep controls and their dependencies in the parent chunk, even for the timeline fallback.
export const loadVisualizer = () => import(/* webpackChunkName: "async-audio-visualizer" */ "./AudioVisualizer");

export const Audio = ({
    playlist: tracks,
    children,
    sources,
    color,
    variant = "outlined",
    size,
    disabled = false,
    styles,
    classNames,
    crossOrigin,
    trackId,
    controls = true,
    showPlaylist = true,
    initialTrackId,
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
}: AudioProps) => {
    void _eventData;
    const { token } = theme.useToken();
    const mediaLocale = useMediaLocale(lang);
    const playlist = React.useMemo(() => tracks ?? [], [tracks]);
    const initialId = useRef(initialTrackId);
    const activeTrack = playlist.find((track) => track.id === (trackId ?? initialId.current)) ?? playlist[0];
    const activeId = activeTrack?.id;
    const options = React.useMemo(
        () =>
            activeTrack
                ? [activeTrack.src]
                : [
                      ...(sources ?? [])
                          .filter(
                              (file) =>
                                  !file.type ||
                                  typeof document === "undefined" ||
                                  document.createElement("audio").canPlayType(file.type)
                          )
                          .map((file) => file.src),
                      src,
                  ].filter((file): file is string => !!file),
        [activeTrack, sources, src]
    );
    const signature = JSON.stringify([activeId, options, crossOrigin]);
    const [retry, setRetry] = useState({ key: "", index: 0 });
    const index = retry.key === signature ? retry.index : 0;
    const url = options[index];

    useEffect(() => {
        if (activeId !== trackId && (activeId || trackId != null)) setProps({ trackId: activeId ?? null });
    }, [activeId, trackId, setProps]);

    const changeTrack = useCallback(
        (nextId: string) => {
            if (nextId !== activeId) setProps({ trackId: nextId, ...(rest.playing == null ? { playing: true } : {}) });
        },
        [activeId, setProps, rest.playing]
    );

    const selectTrack = useCallback(
        (action: MediaCommand["action"], value?: number | string) => {
            if (!activeId) throw new Error("Missing playlist");
            if (action === "selectTrack") {
                if (typeof value !== "string" || !playlist.some((track) => track.id === value))
                    throw new Error("Unknown track");
                changeTrack(value);
                return;
            }
            const currentIndex = playlist.findIndex((track) => track.id === activeId);
            const offset = action === "next" ? 1 : -1;
            changeTrack(playlist[(currentIndex + offset + playlist.length) % playlist.length].id);
        },
        [activeId, changeTrack, playlist]
    );

    const bridge = useMediaBridge({
        source: "audio",
        sourceKey: activeId ?? url ?? "",
        trackId: activeId,
        player: rest,
        events,
        setProps,
        selectTrack,
    });
    const { publish } = bridge;

    useEffect(() => {
        if (activeId) publish("trackchange");
    }, [activeId, publish]);

    const { componentSize, componentDisabled } = ConfigProvider.useConfig();
    useEffect(() => {
        const element = bridge.element;
        return () => {
            if (element) disposeAudioGraph.get(element)?.();
        };
    }, [bridge.element]);
    const resolved = size ?? (componentSize === "medium" ? "middle" : componentSize) ?? "middle";
    const pad = resolved === "small" ? token.paddingXS : resolved === "large" ? token.padding : token.paddingSM;
    const player: Player = {
        kind: "audio",
        media: bridge.element,
        playlist,
        active: activeTrack,
        select: changeTrack,
        step: selectTrack,
        fail: bridge.reportError,
        label: (en, zh) => (mediaLocale.startsWith("zh") ? zh : en),
        color: color ?? mediaAccent,
        size: resolved,
        disabled: disabled || !!componentDisabled,
        styles,
        classNames,
    };
    const root = slot(
        player,
        "root",
        { ...rest, id, className, style, tabIndex, role, dir, lang, hidden, loading_state },
        {
            width: "100%",
            minWidth: 0,
            boxSizing: "border-box",
            color: token.colorText,
            fontFamily: token.fontFamily,
            fontSize:
                resolved === "small" ? token.fontSizeSM : resolved === "large" ? token.fontSizeLG : token.fontSize,
            padding: variant === "borderless" ? 0 : pad,
            borderRadius: token.borderRadiusLG,
            border: variant === "outlined" ? "1px solid " + token.colorBorderSecondary : undefined,
            background: {
                outlined: token.colorBgContainer,
                filled: token.colorFillQuaternary,
                borderless: "transparent",
                floating: token.colorBgElevated,
            }[variant],
            boxShadow: variant === "floating" ? token.boxShadowSecondary : undefined,
        }
    );
    return (
        <div
            {...root}
            style={
                !controls && children == null && !(showPlaylist && playlist.length > 1)
                    ? { ...root.style, display: "none" }
                    : root.style
            }
        >
            <ConfigProvider
                direction={dir === "rtl" || dir === "ltr" ? dir : undefined}
                theme={color ? { token: { colorPrimary: color } } : undefined}
            >
                <I18nProvider locale={mediaLocale}>
                    <MediaContext.Provider value={player}>
                        {url && (
                            <ReactAudioPlayer>
                                <Media
                                    key={JSON.stringify([activeId, url, crossOrigin])}
                                    ref={bridge.setMedia}
                                    crossOrigin={crossOrigin}
                                    src={url}
                                    autoPlay={rest.playing == null && autoplay}
                                    loop={loop}
                                    preload={preload}
                                    {...bridge.handlers}
                                    onError={(event) => {
                                        if (!bridge.isCurrentMedia(event.currentTarget)) return;
                                        if (index + 1 < options.length) setRetry({ key: signature, index: index + 1 });
                                        else bridge.handlers.onError();
                                    }}
                                />
                            </ReactAudioPlayer>
                        )}
                        {children ?? (
                            <>
                                {controls && <AudioControls />}
                                {showPlaylist && playlist.length > 1 && <AudioPlaylist />}
                            </>
                        )}
                    </MediaContext.Provider>
                </I18nProvider>
            </ConfigProvider>
        </div>
    );
};
