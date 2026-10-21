import { useCallback, useEffect, useRef, useState } from "react";
import type { MediaCommand, MediaCommandResult } from "props/extensions/media";
import type { EventSubscriptions } from "props/shared/events";
import { useDashEventPublisher } from "utils/dashEvents";

const DEFAULT_AUDIO_EVENTS = ["play", "pause", "ended", "error", "trackchange"];
const DEFAULT_VIDEO_EVENTS = ["play", "pause", "ended", "error"];
const MIN_PROGRESS_INTERVAL = 500;

interface BridgeOptions {
    source: "audio" | "video";
    sourceKey: string;
    trackId?: string;
    command?: MediaCommand;
    commandResult?: MediaCommandResult;
    events?: EventSubscriptions;
    setProps: (props: Record<string, unknown>) => void;
    selectTrack?: (action: MediaCommand["action"], value?: number | string) => void;
}

export const useMediaBridge = ({
    source,
    sourceKey,
    trackId,
    command,
    commandResult,
    events,
    setProps,
    selectTrack,
}: BridgeOptions) => {
    const mediaRef = useRef<HTMLMediaElement | null>(null);
    const [mediaVersion, setMediaVersion] = useState(0);
    const [readySourceKey, setReadySourceKey] = useState<string | null>(null);
    const lastHandledRef = useRef(-1);
    const lastProgressRef = useRef(0);
    const setPropsRef = useRef(setProps);
    setPropsRef.current = setProps;
    const publisher = useDashEventPublisher(
        source,
        events ?? (source === "audio" ? DEFAULT_AUDIO_EVENTS : DEFAULT_VIDEO_EVENTS),
        setProps
    );
    const emitRef = useRef(publisher.emit);
    const getOptionsRef = useRef(publisher.getOptions);
    emitRef.current = publisher.emit;
    getOptionsRef.current = publisher.getOptions;

    const setMedia = useCallback((element: HTMLMediaElement | null) => {
        if (mediaRef.current === element) return;
        mediaRef.current = element;
        setReadySourceKey(null);
        setMediaVersion((value) => value + 1);
    }, []);

    useEffect(() => {
        setReadySourceKey(null);
        lastProgressRef.current = 0;
    }, [sourceKey]);

    const snapshot = useCallback(() => {
        const media = mediaRef.current;
        return media
            ? {
                  currentTime: Number.isFinite(media.currentTime) ? media.currentTime : 0,
                  ...(Number.isFinite(media.duration) ? { duration: media.duration } : {}),
                  ...(trackId ? { trackId } : {}),
              }
            : { ...(trackId ? { trackId } : {}) };
    }, [trackId]);

    const publish = useCallback(
        (name: string) => {
            emitRef.current(name, name === "timeupdate" ? "viewport" : "lifecycle", snapshot());
        },
        [snapshot]
    );

    const onTimeUpdate = useCallback(() => {
        const subscription = getOptionsRef.current("timeupdate");
        if (!subscription) return;
        const now = Date.now();
        const interval = Math.max(MIN_PROGRESS_INTERVAL, subscription.throttle ?? 1000);
        if (now - lastProgressRef.current < interval) return;
        lastProgressRef.current = now;
        publish("timeupdate");
    }, [publish]);

    const onError = useCallback(() => {
        const error = mediaRef.current?.error;
        emitRef.current("error", "lifecycle", {
            ...(trackId ? { trackId } : {}),
            ...(error ? { code: error.code } : {}),
            message: "Media playback failed",
        });
    }, [trackId]);

    useEffect(() => {
        if (!command || !Number.isSafeInteger(command.seq) || command.seq < 0) return;
        if (command.seq <= Math.max(lastHandledRef.current, commandResult?.seq ?? -1)) return;
        const media = mediaRef.current;
        if (!media) return;
        if (command.sourceKey && command.sourceKey !== sourceKey) {
            lastHandledRef.current = command.seq;
            setPropsRef.current({ commandResult: { seq: command.seq, ok: false, error: "Source changed" } });
            return;
        }
        if (!["selectTrack", "next", "previous"].includes(command.action) && readySourceKey !== sourceKey) return;

        lastHandledRef.current = command.seq;
        const finish = (error?: string) => {
            if (lastHandledRef.current !== command.seq) return;
            setPropsRef.current({ commandResult: { seq: command.seq, ok: !error, ...(error ? { error } : {}) } });
        };
        try {
            if (command.action === "play") {
                void media.play().then(
                    () => finish(),
                    () => finish("Playback was blocked or unavailable")
                );
            } else if (command.action === "pause") {
                media.pause();
                finish();
            } else if (command.action === "seek" && typeof command.value === "number" && command.value >= 0) {
                media.currentTime = command.value;
                finish();
            } else if (
                command.action === "setVolume" &&
                typeof command.value === "number" &&
                command.value >= 0 &&
                command.value <= 1
            ) {
                media.volume = command.value;
                finish();
            } else if (["selectTrack", "next", "previous"].includes(command.action) && selectTrack) {
                selectTrack(command.action, command.value);
                finish();
            } else {
                finish("Unsupported command or value");
            }
        } catch {
            finish("Media operation failed");
        }
    }, [command, commandResult?.seq, mediaVersion, readySourceKey, selectTrack, sourceKey]);

    return {
        setMedia,
        onLoadedMetadata: () => setReadySourceKey(sourceKey),
        onCanPlay: () => setReadySourceKey(sourceKey),
        onPlay: () => publish("play"),
        onPause: () => publish("pause"),
        onEnded: () => publish("ended"),
        onSeeked: () => {
            publish("timeupdate");
        },
        onTimeUpdate,
        onError,
        publish,
    };
};
