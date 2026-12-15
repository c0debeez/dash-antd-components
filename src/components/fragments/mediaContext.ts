import { createContext, useContext, useEffect, useReducer } from "react";
import type { CSSProperties } from "react";
import type { AudioProps, AudioTrack } from "props/extensions/Audio";
import type { DashBaseProps } from "props/shared/dash";
import { stringifyId } from "utils/dash3";

import type { VideoProps } from "props/extensions/Video";
export const mediaAccent = "#228be6";
export type Part<T> = Omit<T, "setProps">;
export interface Player extends CommonPlayer {
    kind: "audio";

    playlist: AudioTrack[];
    active?: AudioTrack;
    select: (id: string) => void;
    step: (direction: "next" | "previous") => void;
}
export interface CommonPlayer {
    kind: "audio" | "video";
    media: HTMLMediaElement | null;
    fail: (message: string) => void;
    label: (english: string, chinese: string) => string;
    color: string;
    size: NonNullable<AudioProps["size"]>;
    disabled: boolean;
    styles?: AudioProps["styles"] & VideoProps["styles"];
    classNames?: AudioProps["classNames"] & VideoProps["classNames"];
}

export const MediaContext = createContext<Player | (CommonPlayer & { kind: "video" }) | null>(null);
// A media element may be connected to Web Audio only once, even when the spectrum is toggled.
export const disposeAudioGraph = new WeakMap<HTMLMediaElement, () => void>();

export function slot(
    player: CommonPlayer,
    name: keyof NonNullable<CommonPlayer["styles"]>,
    props: Partial<DashBaseProps> = {},
    base: CSSProperties = {}
) {
    const { id, style, className, role, lang, dir, tabIndex, hidden } = props;
    return {
        ...Object.fromEntries(Object.entries(props).filter(([key]) => /^(aria|data)-/.test(key))),
        id: id == null ? undefined : stringifyId(id),
        role,
        lang,
        dir,
        tabIndex,
        hidden,
        className: ["dac-" + player.kind + "-" + name, player.classNames?.[name], className].filter(Boolean).join(" "),
        style: { ...base, ...player.styles?.[name], ...style } as CSSProperties,
    };
}

// Subscribe only the controls that display continuously changing media state.
export function useMediaPlayer(events = "") {
    const player = useContext(MediaContext);
    const media = player?.media;
    const [, refresh] = useReducer((n) => n + 1, 0);
    useEffect(() => {
        if (!media || !events) return;
        const names = events.split(" ");
        names.forEach((event) => media.addEventListener(event, refresh));
        return () => names.forEach((event) => media.removeEventListener(event, refresh));
    }, [media, events]);
    return player;
}

export function seconds(value: number, full = false) {
    const n = Math.floor(Number.isFinite(value) ? Math.max(value, 0) : 0);
    const parts = [Math.floor(n / 60) % 60, n % 60];
    if (full || n >= 3600) parts.unshift(Math.floor(n / 3600));
    return parts.map((part) => String(part).padStart(2, "0")).join(":");
}

export function seek(media: HTMLMediaElement | null, time: number) {
    if (media && Number.isFinite(media.duration)) media.currentTime = Math.max(0, Math.min(time, media.duration));
}
export function usePlayer(events = "") {
    const a = useMediaPlayer(events);
    return a?.kind === "audio" ? a : null;
}
