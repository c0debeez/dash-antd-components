import { Audio, AudioPlayer as ReactAudioPlayer, AudioSkin } from "@videojs/react/audio";
import { I18nProvider } from "@videojs/react/i18n";
import "@videojs/react/audio/skin.css";
import { theme } from "antd";
import React, { useCallback, useEffect, useRef, useState } from "react";
import type { AudioPlayerProps } from "props/extensions/AudioPlayer";
import type { MediaCommand } from "props/extensions/media";
import { getLoadingState } from "utils/dash3";
import { useMediaBridge } from "./mediaBridge";
import { useMediaLocale } from "./mediaLocale";

const AudioPlayer = ({
    playlist,
    initialTrackId,
    autoplay = false,
    loop = false,
    preload = "metadata",
    command,
    commandResult,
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
    const [trackId, setTrackId] = useState(() => initialTrackId ?? playlist[0]?.id);
    const playAfterSwitch = useRef(false);
    const activeTrack = playlist.find((track) => track.id === trackId) ?? playlist[0];
    const activeId = activeTrack?.id;

    useEffect(() => {
        if (activeId && activeId !== trackId) setTrackId(activeId);
    }, [activeId, trackId]);

    const changeTrack = useCallback(
        (nextId: string) => {
            if (nextId === activeId || !playlist.some((track) => track.id === nextId)) return;
            playAfterSwitch.current = true;
            setTrackId(nextId);
        },
        [activeId, playlist]
    );

    const selectTrack = useCallback(
        (action: MediaCommand["action"], value?: number | string) => {
            if (!activeId || playlist.length === 0) return;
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
        sourceKey: activeId ?? "",
        trackId: activeId,
        command,
        commandResult,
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
    if (!activeTrack) {
        return (
            <div
                {...attributes}
                id={id}
                className={className}
                style={style}
                tabIndex={tabIndex}
                role={role}
                dir={dir}
                lang={lang}
                hidden={hidden}
                data-dash-is-loading={getLoadingState(loading_state)}
            />
        );
    }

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
            data-dash-is-loading={getLoadingState(loading_state)}
        >
            <I18nProvider locale={mediaLocale}>
                <ReactAudioPlayer>
                    <AudioSkin
                        style={
                            {
                                width: "100%",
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
                            key={activeId}
                            ref={bridge.setMedia}
                            src={activeTrack.src}
                            autoPlay={autoplay}
                            loop={loop}
                            preload={preload}
                            onLoadedMetadata={bridge.onLoadedMetadata}
                            onCanPlay={(event) => {
                                bridge.onCanPlay();
                                if (playAfterSwitch.current) {
                                    playAfterSwitch.current = false;
                                    void event.currentTarget.play().catch(() => bridge.onError());
                                }
                            }}
                            onPlay={bridge.onPlay}
                            onPause={bridge.onPause}
                            onEnded={bridge.onEnded}
                            onSeeked={bridge.onSeeked}
                            onTimeUpdate={bridge.onTimeUpdate}
                            onError={bridge.onError}
                        />
                    </AudioSkin>
                </ReactAudioPlayer>
            </I18nProvider>
            {playlist.length > 1 && (
                <div role="list" style={{ display: "flex", flexWrap: "wrap", gap: 8, marginTop: 8 }}>
                    {playlist.map((track) => (
                        <button
                            key={track.id}
                            type="button"
                            onClick={() => changeTrack(track.id)}
                            aria-current={track.id === activeId ? "true" : undefined}
                            style={{
                                border: `1px solid ${track.id === activeId ? token.colorPrimary : token.colorBorder}`,
                                borderRadius: token.borderRadius,
                                background: token.colorBgContainer,
                                color: token.colorText,
                                cursor: "pointer",
                                fontFamily: token.fontFamily,
                                padding: "4px 10px",
                            }}
                        >
                            {track.title ?? track.id}
                        </button>
                    ))}
                </div>
            )}
        </div>
    );
};

export default AudioPlayer;
