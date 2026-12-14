import { useCallback, useEffect, useRef, useState } from "react";
import type { MediaCommand, MediaBaseProps } from "props/extensions/media";
import type { EventSubscriptions } from "props/shared/events";
import { useDashEventPublisher } from "utils/dashEvents";

const DEFAULT_AUDIO_EVENTS = ["play", "pause", "ended", "error", "trackchange"];
const DEFAULT_VIDEO_EVENTS = ["play", "pause", "ended", "error"];
const MIN_PROGRESS_INTERVAL = 500;

interface BridgeOptions {
    source: "audio" | "video";
    sourceKey: string;
    trackId?: string;
    player: Partial<MediaBaseProps>;
    events?: EventSubscriptions;
    setProps: (props: Record<string, unknown>) => void;
    selectTrack?: (action: MediaCommand["action"], value?: number | string) => void;
}

export const useMediaBridge = ({
    source,
    sourceKey,
    trackId,
    player,
    events,
    setProps,
    selectTrack,
}: BridgeOptions) => {
    const { command, commandResult, playing, muted, volume, playbackRate } = player;
    const mediaRef = useRef<HTMLMediaElement | null>(null);
    const [element, setElement] = useState<HTMLMediaElement | null>(null);
    const pendingSeek = useRef<((error?: string) => void) | null>(null);
    const lastHandledRef = useRef(-1);
    const lastProgressRef = useRef(0);
    const setPropsRef = useRef(setProps);
    setPropsRef.current = setProps;
    const publisher = useDashEventPublisher(
        source,
        events ?? (source === "audio" ? DEFAULT_AUDIO_EVENTS : DEFAULT_VIDEO_EVENTS),
        (update) => {
            const event = update.eventData as { name: string; detail?: { currentTime?: number } };
            const time = event.detail?.currentTime;
            setProps(event.name === "timeupdate" && time != null ? { ...update, currentTime: time } : update);
        }
    );
    const { emit, getOptions, reset, cancelPending } = publisher;

    const setMedia = useCallback(
        (element: HTMLMediaElement | null) => {
            if (mediaRef.current === element) return;
            reset();
            if (element) pendingSeek.current?.("Source changed");
            mediaRef.current = element;
            setElement(element);
            lastProgressRef.current = 0;
        },
        [reset]
    );

    // Read the latest Dash values without reapplying controls on unrelated renders.
    const playerRef = useRef(player);
    playerRef.current = player;
    const sync = useCallback((changes: Partial<MediaBaseProps>) => {
        const delta = Object.fromEntries(
            Object.entries(changes).filter(
                ([key, value]) => (playerRef.current[key as keyof MediaBaseProps] ?? null) !== value
            )
        );
        if (Object.keys(delta).length) setPropsRef.current(delta);
    }, []);

    useEffect(() => {
        if (element !== mediaRef.current) return;
        if (!element) pendingSeek.current?.("Source changed");
        sync({
            ended: false,
            duration: element && Number.isFinite(element.duration) ? element.duration : null,
            ...(playerRef.current.currentTime != null ? { currentTime: 0 } : {}),
        });
    }, [element, sync]);

    useEffect(() => {
        if (element && muted != null && element.muted !== muted) element.muted = muted;
    }, [element, muted]);

    useEffect(() => {
        if (element && volume != null && element.volume !== volume) {
            try {
                if (!Number.isFinite(volume) || volume < 0 || volume > 1) sync({ volume: element.volume });
                else element.volume = volume;
            } catch {
                sync({ volume: element.volume });
            }
        }
    }, [element, volume, sync]);

    useEffect(() => {
        if (element && playbackRate != null && element.playbackRate !== playbackRate) {
            try {
                if (!Number.isFinite(playbackRate) || playbackRate <= 0) {
                    sync({ playbackRate: element.playbackRate });
                    return;
                }
                element.playbackRate = playbackRate;
                element.defaultPlaybackRate = element.playbackRate;
            } catch {
                sync({ playbackRate: element.playbackRate });
            }
        }
    }, [element, playbackRate, sync]);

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
            emit(name, name === "timeupdate" ? "viewport" : "lifecycle", snapshot());
        },
        [emit, snapshot]
    );

    const onTimeUpdate = useCallback(() => {
        const subscription = getOptions("timeupdate");
        if (!subscription) return;
        const now = Date.now();
        const interval = Math.max(MIN_PROGRESS_INTERVAL, subscription.throttle ?? 1000);
        if (now - lastProgressRef.current < interval) return;
        lastProgressRef.current = now;
        publish("timeupdate");
    }, [publish, getOptions]);

    // A lifecycle boundary commits the final position, not another throttled sample.
    const finalPosition = () => {
        if (!getOptions("timeupdate")) return {};
        cancelPending("timeupdate");
        const currentTime = mediaRef.current?.currentTime;
        return currentTime != null && Number.isFinite(currentTime) ? { currentTime } : {};
    };

    const onError = useCallback(() => {
        pendingSeek.current?.("Media unavailable");
        sync({ playing: false });
        const error = mediaRef.current?.error;
        emit("error", "lifecycle", {
            ...(trackId ? { trackId } : {}),
            ...(error ? { code: error.code } : {}),
            message: "Media playback failed",
        });
    }, [trackId, sync, emit]);

    useEffect(() => {
        if (!element || element !== mediaRef.current || playing == null) return;
        if (!playing) {
            element.pause();
            return;
        }
        if (!element.paused) return;
        let active = true;
        void element.play().catch(() => {
            if (active && element === mediaRef.current && element.paused && !element.error) onError();
        });
        return () => {
            active = false;
        };
    }, [playing, element, onError]);

    useEffect(() => {
        if (!command || !Number.isSafeInteger(command.seq) || command.seq < 0) return;
        if (command.seq <= Math.max(lastHandledRef.current, commandResult?.seq ?? -1)) return;
        const media = mediaRef.current;
        if (!media || media !== element) return;
        pendingSeek.current?.("Superseded by a newer command");
        if (command.sourceKey && command.sourceKey !== sourceKey) {
            lastHandledRef.current = command.seq;
            setPropsRef.current({ commandResult: { seq: command.seq, ok: false, error: "Source changed" } });
            return;
        }

        lastHandledRef.current = command.seq;
        const finish = (error?: string) => {
            if ((mediaRef.current !== media && error !== "Source changed") || lastHandledRef.current !== command.seq)
                return;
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
            } else if (
                command.action === "seek" &&
                typeof command.value === "number" &&
                Number.isFinite(command.value) &&
                command.value >= 0
            ) {
                const time = command.value;
                const seek = () => {
                    try {
                        media.currentTime = time;
                        finish();
                    } catch {
                        finish("Seek failed");
                    }
                };
                if (media.error) finish("Media unavailable");
                else if (media.readyState > 0) seek();
                else {
                    pendingSeek.current = (error) => {
                        pendingSeek.current = null;
                        if (error) finish(error);
                        else seek();
                    };
                    if (media.networkState !== media.NETWORK_LOADING) media.load();
                }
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
            pendingSeek.current = null;
            finish("Media operation failed");
        }
    }, [command, commandResult?.seq, element, selectTrack, sourceKey]);

    return {
        setMedia,
        handlers: {
            onLoadedMetadata: () => pendingSeek.current?.(),
            onDurationChange: () => {
                const duration = mediaRef.current?.duration;
                sync({ duration: Number.isFinite(duration) ? duration : null });
            },
            onVolumeChange: () => {
                const media = mediaRef.current;
                if (media) sync({ volume: media.volume, muted: media.muted });
            },
            onRateChange: () => {
                if (mediaRef.current) sync({ playbackRate: mediaRef.current.playbackRate });
            },
            onPlay: () => {
                sync({ playing: true, ended: false });
                publish("play");
            },
            onPause: () => {
                sync({ playing: false, ...finalPosition() });
                publish("pause");
            },
            onEnded: () => {
                sync({ playing: false, ended: true, ...finalPosition() });
                publish("ended");
            },
            onSeeked: () => {
                sync({ ended: !!mediaRef.current?.ended, ...finalPosition() });
                publish("timeupdate");
            },
            onTimeUpdate,
            onError,
        },
        publish,
    };
};
