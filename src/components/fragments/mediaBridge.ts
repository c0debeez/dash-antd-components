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
    setProps?: (props: Record<string, unknown>) => void;
    waitForMetadata?: boolean;
    selectTrack?: (action: MediaCommand["action"], value?: number | string) => void;
}

export const useMediaBridge = ({
    source,
    sourceKey,
    trackId,
    player,
    events,
    setProps,
    waitForMetadata = false,
    selectTrack,
}: BridgeOptions) => {
    const { command, commandResult, playing, muted, volume, playbackRate } = player;
    const mediaRef = useRef<HTMLMediaElement | null>(null);
    const [element, setElement] = useState<HTMLMediaElement | null>(null);
    const pendingMetadata = useRef<((error?: string) => void) | null>(null);
    const pendingPlay = useRef<((error: string) => void) | null>(null);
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
            setProps?.(event.name === "timeupdate" && time != null ? { ...update, currentTime: time } : update);
        }
    );
    const { emit, getOptions, reset, cancelPending } = publisher;

    const setMedia = useCallback(
        (element: HTMLMediaElement | null) => {
            if (mediaRef.current === element) return;
            reset();
            if (element) {
                pendingMetadata.current?.("Source changed");
                pendingPlay.current?.("Source changed");
            }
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
        if (Object.keys(delta).length) setPropsRef.current?.(delta);
    }, []);

    useEffect(() => {
        if (element !== mediaRef.current) return;
        if (!element) {
            pendingMetadata.current?.("Source changed");
            pendingPlay.current?.("Source changed");
        }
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
        (name: string, detail?: Record<string, string | boolean | number>) => {
            emit(name, name === "timeupdate" ? "viewport" : "lifecycle", { ...snapshot(), ...detail });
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

    const reportError = useCallback(
        (message: string) => {
            pendingMetadata.current?.("Media unavailable");
            sync({ playing: false });
            const error = mediaRef.current?.error;
            emit("error", "lifecycle", {
                ...(trackId ? { trackId } : {}),
                ...(error ? { code: error.code } : {}),
                message,
            });
        },
        [trackId, sync, emit]
    );
    const onError = useCallback(() => reportError("Media playback failed"), [reportError]);

    useEffect(() => {
        if (!element || element !== mediaRef.current || playing == null) return;
        if (!playing) {
            element.pause();
            return;
        }
        if (!element.paused) return;
        let active = true;
        const play = () => {
            if (!active || element !== mediaRef.current) return;
            void element.play().catch(() => {
                if (active && element === mediaRef.current && element.paused && !element.error) onError();
            });
        };
        // The HLS adapter attaches a new MediaSource after mount, which aborts early play requests.
        if (waitForMetadata && !element.readyState) element.addEventListener("loadedmetadata", play, { once: true });
        else play();
        return () => {
            active = false;
            element.removeEventListener("loadedmetadata", play);
        };
    }, [playing, element, onError, waitForMetadata]);

    useEffect(() => {
        if (!command || !Number.isSafeInteger(command.seq) || command.seq < 0) return;
        if (command.seq <= Math.max(lastHandledRef.current, commandResult?.seq ?? -1)) return;
        const media = mediaRef.current;
        if (!media || media !== element) return;
        pendingPlay.current?.("Superseded by a newer command");
        pendingMetadata.current?.("Superseded by a newer command");
        if (command.sourceKey && command.sourceKey !== sourceKey) {
            lastHandledRef.current = command.seq;
            setPropsRef.current?.({ commandResult: { seq: command.seq, ok: false, error: "Source changed" } });
            return;
        }

        lastHandledRef.current = command.seq;
        let finished = false;
        const finish = (error?: string) => {
            if (finished) return;
            if ((mediaRef.current !== media && error !== "Source changed") || lastHandledRef.current !== command.seq)
                return;
            finished = true;
            pendingPlay.current = null;
            setPropsRef.current?.({ commandResult: { seq: command.seq, ok: !error, ...(error ? { error } : {}) } });
        };
        const withMetadata = (run: () => void) => {
            if (media.error) finish("Media unavailable");
            else if (media.readyState > 0) run();
            else {
                pendingMetadata.current = (error) => {
                    pendingMetadata.current = null;
                    if (error) finish(error);
                    else run();
                };
                if (!waitForMetadata && media.networkState !== media.NETWORK_LOADING) media.load();
            }
        };
        try {
            if (command.action === "play") {
                const play = () => {
                    pendingPlay.current = finish;
                    void media.play().then(
                        () => finish(),
                        () => finish("Playback was blocked or unavailable")
                    );
                };
                if (waitForMetadata) withMetadata(play);
                else play();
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
                withMetadata(seek);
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
            pendingMetadata.current = null;
            finish("Media operation failed");
        }
    }, [command, commandResult?.seq, element, selectTrack, sourceKey, waitForMetadata]);

    return {
        element,
        setMedia,
        reportError,
        isCurrentMedia: (media: HTMLMediaElement) => mediaRef.current === media,
        handlers: {
            onLoadedMetadata: () => pendingMetadata.current?.(),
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
