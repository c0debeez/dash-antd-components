import { useCallback, useEffect, useMemo, useRef } from "react";
import type { AudioProps, AudioTrack } from "props/extensions/Audio";
import type { MediaCommand } from "props/extensions/media";

export function useAudioPlaylist(
    playlist: AudioTrack[],
    trackId: string | undefined,
    initialTrackId: string | undefined,
    shuffle: boolean | undefined,
    playing: boolean | undefined,
    setProps: AudioProps["setProps"]
) {
    const initial = useRef(initialTrackId);
    const activeTrack = playlist.find((t) => t.id === (trackId ?? initial.current)) ?? playlist[0];
    const activeId = activeTrack?.id;
    const ids = JSON.stringify(playlist.map((t) => t.id));
    const current = useRef(activeId);
    current.current = activeId;
    // Keep a stable permutation across Dash echoes and metadata-only updates.
    const order = useMemo(() => {
        const list: string[] = JSON.parse(ids);
        if (shuffle && list.length > 1) {
            const first = list.indexOf(current.current);
            if (first > 0) [list[0], list[first]] = [list[first], list[0]];
            for (let i = list.length - 1; i > 1; i--) {
                const j = 1 + Math.floor(Math.random() * i);
                [list[i], list[j]] = [list[j], list[i]];
            }
        }
        return list;
    }, [ids, shuffle]);
    useEffect(() => {
        if (activeId !== trackId && (activeId != null || trackId != null)) setProps?.({ trackId: activeId ?? null });
    }, [activeId, trackId, setProps]);
    const changeTrack = useCallback(
        (id: string, resume = false) => {
            if (id !== activeId) setProps?.({ trackId: id, ...(resume || playing == null ? { playing: true } : {}) });
        },
        [activeId, playing, setProps]
    );
    const index = order.indexOf(activeId);
    const selectTrack = useCallback(
        (action: MediaCommand["action"], value?: number | string, resume = false) => {
            if (index < 0) throw new Error("Missing playlist");
            if (action === "selectTrack") {
                if (typeof value !== "string" || !order.includes(value)) throw new Error("Unknown track");
                changeTrack(value);
            } else changeTrack(order[(index + (action === "next" ? 1 : -1) + order.length) % order.length], resume);
        },
        [index, order, changeTrack]
    );
    return { activeTrack, changeTrack, selectTrack, nextId: order[index + 1] };
}

// The browser has one media session per document; only the last playing instance owns it.
let releaseOwner: (() => void) | undefined;
export function useAudioSession(
    enabled: boolean,
    media: HTMLMediaElement | null,
    track: AudioTrack | undefined,
    multi: boolean,
    step: (action: "next" | "previous") => void,
    fail: (message: string) => void
) {
    const latest = useRef({ step, fail });
    latest.current = { step, fail };
    const { title, artist, cover } = track ?? {};
    useEffect(() => {
        if (!enabled || !media || !navigator.mediaSession) return;
        const session = navigator.mediaSession;
        const actions: MediaSessionAction[] = [];
        const bind = (action: MediaSessionAction, handler: MediaSessionActionHandler) => {
            try {
                session.setActionHandler(action, handler);
                actions.push(action);
            } catch {
                /* Not every platform implements track controls. */
            }
        };
        function release() {
            if (releaseOwner !== release) return;
            releaseOwner = undefined;
            for (const action of actions.splice(0)) session.setActionHandler(action, null);
            session.metadata = null;
        }
        function claim() {
            releaseOwner?.();
            releaseOwner = release;
            if (typeof MediaMetadata !== "undefined") {
                const info = { title: title ?? document.title, artist };
                try {
                    session.metadata = new MediaMetadata({ ...info, artwork: cover ? [{ src: cover }] : [] });
                } catch {
                    session.metadata = new MediaMetadata(info);
                }
            }
            bind("play", () => {
                void media!.play().catch(() => latest.current.fail("Media playback failed"));
            });
            bind("pause", () => media!.pause());
            if (multi) {
                bind("nexttrack", () => latest.current.step("next"));
                bind("previoustrack", () => latest.current.step("previous"));
            }
        }
        media.addEventListener("playing", claim);
        if (!media.paused) claim();
        return () => {
            media.removeEventListener("playing", claim);
            release();
        };
    }, [enabled, media, multi, title, artist, cover]);
}
