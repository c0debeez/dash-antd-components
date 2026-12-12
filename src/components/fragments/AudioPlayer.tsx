import { Audio, AudioPlayer as ReactAudioPlayer, AudioSkin } from "@videojs/react/audio";
import { I18nProvider } from "@videojs/react/i18n";
import "@videojs/react/audio/skin.css";
import { Button, Flex, theme } from "antd";
import React, { useCallback, useEffect, useRef } from "react";
import type { AudioPlayerProps } from "props/extensions/AudioPlayer";
import type { MediaCommand } from "props/extensions/media";
import { getLoadingState } from "utils/dash3";
import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";

const AudioPlayer = ({
    playlist: tracks,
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
}: AudioPlayerProps) => {
    void _eventData;
    const { token } = theme.useToken();
    const mediaLocale = useMediaLocale(lang);
    const playlist = React.useMemo(() => tracks ?? [], [tracks]);
    const initialId = useRef(initialTrackId);
    const activeTrack = playlist.find((track) => track.id === (trackId ?? initialId.current)) ?? playlist[0];
    const activeId = activeTrack?.id;
    const url = activeTrack?.src ?? src;
    const loading = getLoadingState(loading_state) || undefined;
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

    const attributes = Object.fromEntries(
        Object.entries(rest).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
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
            data-dash-is-loading={loading}
        >
            {url && (
                <I18nProvider locale={mediaLocale}>
                    <ReactAudioPlayer>
                        <AudioSkin
                            style={
                                {
                                    width: "100%",
                                    display: controls ? undefined : "none",
                                    "--media-accent-color": token.colorPrimary,
                                    "--media-background": token.colorBgContainer,
                                    "--media-foreground": token.colorText,
                                    "--media-muted-foreground": token.colorTextSecondary,
                                    "--media-border": token.colorBorder,
                                    "--media-font-family": token.fontFamily,
                                } as React.CSSProperties
                            }
                        >
                            <Audio
                                key={JSON.stringify([activeId, url])}
                                ref={bridge.setMedia}
                                src={url}
                                autoPlay={rest.playing == null && autoplay}
                                loop={loop}
                                preload={preload}
                                {...bridge.handlers}
                            />
                        </AudioSkin>
                    </ReactAudioPlayer>
                </I18nProvider>
            )}
            {showPlaylist && playlist.length > 1 && (
                <Flex wrap gap={8} style={{ marginTop: 8 }}>
                    {playlist.map((track) => (
                        <Button
                            key={track.id}
                            type={track.id === activeId ? "primary" : "default"}
                            onClick={() => changeTrack(track.id)}
                            aria-current={track.id === activeId ? "true" : undefined}
                        >
                            {track.title ?? track.id}
                        </Button>
                    ))}
                </Flex>
            )}
        </div>
    );
};

export default AudioPlayer;
