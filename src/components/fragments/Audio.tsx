import ConfigProvider from "antd/es/config-provider";
import theme from "antd/es/theme";
import React, { useEffect, useState } from "react";
import type { AudioProps } from "props/extensions/Audio";
import { useAudioPlaylist, useAudioSession } from "./audioHooks";

import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";
import { MediaContext, slot, type Player, disposeAudioGraph } from "./mediaContext";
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
    repeat,
    shuffle,
    autoAdvance = repeat === "all",
    mediaSession = false,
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
    const { activeTrack, changeTrack, selectTrack, nextId } = useAudioPlaylist(
        playlist,
        trackId,
        initialTrackId,
        shuffle,
        rest.playing,
        setProps
    );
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
    const repeatOne = repeat === undefined ? loop : repeat === "one";
    const advance = autoAdvance && !repeatOne && playlist.length > 1 && (nextId != null || repeat === "all");

    useEffect(() => {
        if (activeId) publish("trackchange");
    }, [activeId, publish]);

    const { componentSize, componentDisabled } = ConfigProvider.useConfig();
    useAudioSession(
        mediaSession && !disabled && !componentDisabled,
        bridge.element,
        activeTrack,
        playlist.length > 1,
        selectTrack,
        bridge.reportError
    );
    useEffect(() => {
        const element = bridge.element;
        return () => {
            if (element) {
                element.pause();
                disposeAudioGraph.get(element)?.();
            }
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
        color: color ?? token.colorPrimary,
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
                <MediaContext.Provider value={player}>
                    {url && (
                        <audio
                            key={JSON.stringify([activeId, url, crossOrigin])}
                            ref={bridge.setMedia}
                            crossOrigin={crossOrigin}
                            src={url}
                            autoPlay={rest.playing == null && autoplay}
                            loop={repeatOne || (autoAdvance && repeat === "all" && playlist.length === 1)}
                            preload={preload}
                            {...bridge.handlers}
                            onEnded={(event) => {
                                if (!bridge.isCurrentMedia(event.currentTarget)) return;
                                bridge.handlers.onEnded();
                                if (advance) selectTrack("next", undefined, true);
                            }}
                            onError={(event) => {
                                if (!bridge.isCurrentMedia(event.currentTarget)) return;
                                if (index + 1 < options.length) setRetry({ key: signature, index: index + 1 });
                                else bridge.handlers.onError();
                            }}
                        />
                    )}
                    {children ?? (
                        <>
                            {controls && <AudioControls />}
                            {showPlaylist && playlist.length > 1 && <AudioPlaylist />}
                        </>
                    )}
                </MediaContext.Provider>
            </ConfigProvider>
        </div>
    );
};
