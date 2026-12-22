import React, { useEffect, useState } from "react";
import type { VideoProps } from "props/extensions/Video";
import type { VideoState } from "./VideoControls";
import { seek } from "./mediaContext";
import { matches, parseShortcut } from "utils/shortcut";

const defaults = {
    togglePlay: ["space", "k"],
    toggleMute: "m",
    toggleFullscreen: "f",
    togglePiP: "p",
    toggleCaptions: "c",
    seekForward: "right",
    seekBackward: "left",
    skipForward: "l",
    skipBackward: "j",
    volumeUp: "up",
    volumeDown: "down",
    start: "home",
    end: "end",
};
export function handleVideoKey(
    e: React.KeyboardEvent,
    v: VideoState,
    options: VideoProps["shortcuts"],
    play: () => void
) {
    const m = v.media;
    if (
        !m ||
        v.disabled ||
        options === false ||
        e.nativeEvent.isComposing ||
        e.defaultPrevented ||
        e.target !== e.currentTarget
    )
        return;
    const bindings = { ...defaults, ...(typeof options === "object" ? options : {}) };
    const key = (Object.keys(bindings) as (keyof typeof defaults)[]).find((k) => {
        const keys = bindings[k];
        return (
            keys &&
            (Array.isArray(keys) ? keys : [keys]).some((b) => {
                const parsed = parseShortcut(b);
                return parsed && matches(parsed, e.nativeEvent);
            })
        );
    });
    const actions: Record<keyof typeof defaults, (() => void) | undefined> = {
        togglePlay: play,
        toggleMute: () => {
            m.muted = !m.muted;
        },
        toggleFullscreen: v.toggleFullscreen,
        togglePiP: v.togglePiP,
        toggleCaptions: v.tracks.length ? () => v.choose(v.language ? "" : v.tracks[0].srcLang) : undefined,
        seekForward: () => seek(m, m.currentTime + 5),
        seekBackward: () => seek(m, m.currentTime - 5),
        skipForward: () => seek(m, m.currentTime + 10),
        skipBackward: () => seek(m, m.currentTime - 10),
        volumeUp: () => {
            m.volume = Math.min(1, m.volume + 0.1);
        },
        volumeDown: () => {
            m.volume = Math.max(0, m.volume - 0.1);
        },
        start: () => seek(m, 0),
        end: () => seek(m, m.duration),
    };
    const action = key
        ? actions[key]
        : !e.altKey && !e.ctrlKey && !e.metaKey && !e.shiftKey && /^[0-9]$/.test(e.key)
          ? () => seek(m, (m.duration * Number(e.key)) / 10)
          : undefined;
    if (action) {
        e.preventDefault();
        if (!e.repeat || !key?.startsWith("toggle")) action();
    }
}

export function useVideoStatus(
    m: HTMLVideoElement | null,
    root: React.RefObject<HTMLDivElement | null>,
    p: VideoProps,
    publish: (name: string, detail?: Record<string, boolean>) => void
) {
    const [state, set] = useState({
        playing: false,
        ended: false,
        started: false,
        buffering: false,
        pip: false,
        fullscreen: false,
    });
    const latest = React.useRef(p);
    latest.current = p;
    useEffect(() => {
        let buffering = false,
            started = false;
        const sync = (event?: Event) => {
            if (m && !m.isConnected) return;
            const name = event?.type;
            if (name === "waiting" || name === "seeking") buffering = true;
            if (!m || m.paused || m.ended || ["playing", "canplay", "seeked", "error"].includes(name ?? ""))
                buffering = false;
            started = started || (!!m && (!m.paused || m.currentTime > 0));
            const pip = !!m && (document.pictureInPictureElement === m || m.ownerDocument !== document),
                fullscreen = !!root.current && document.fullscreenElement === root.current;
            set({ playing: !!m && !m.paused, ended: !!m?.ended, started, buffering, pip, fullscreen });
            const values = {
                videoWidth: m?.videoWidth ?? 0,
                videoHeight: m?.videoHeight ?? 0,
                pictureInPicture: pip,
                fullscreen,
                buffering,
            };
            const props = latest.current;
            const delta = Object.fromEntries(
                Object.entries(values).filter(
                    ([k, val]) => (props[k as keyof VideoProps] ?? (typeof val === "boolean" ? false : 0)) !== val
                )
            );
            if (Object.keys(delta).length) props.setProps?.(delta);
            if (name === "fullscreenchange") {
                if ("fullscreen" in delta) publish(name, { fullscreen });
            } else if (name === "enterpictureinpicture" || name === "leavepictureinpicture" || name === "dacpipchange")
                publish("pictureinpicturechange", { pictureInPicture: pip });
            else if (name && !["play", "pause", "ended", "error"].includes(name)) publish(name);
        };
        const events =
            "dacpipchange enterpictureinpicture leavepictureinpicture resize loadedmetadata play pause ended waiting playing seeking seeked canplay error volumechange ratechange".split(
                " "
            );
        sync();
        events.forEach((name) => m?.addEventListener(name, sync));
        document.addEventListener("fullscreenchange", sync);
        return () => {
            events.forEach((name) => m?.removeEventListener(name, sync));
            document.removeEventListener("fullscreenchange", sync);
        };
    }, [m, root, publish]);
    return state;
}

export function useCaptions(m: HTMLVideoElement | null, language: string, pip: boolean, tracks: VideoProps["tracks"]) {
    const [text, set] = useState("");
    useEffect(() => {
        set("");
        if (!m) return;
        const nodes = Array.from(m.querySelectorAll("track"));
        const active = nodes.find((t) => t.srclang === language)?.track;
        nodes.forEach((t) => {
            t.track.mode = t.track === active ? (pip ? "showing" : "hidden") : "disabled";
        });
        if (!active || pip) return;
        const update = () => set(Array.from(active.activeCues ?? [], (c) => (c as VTTCue).text).join("\n"));
        active.addEventListener("cuechange", update);
        update();
        return () => active.removeEventListener("cuechange", update);
    }, [m, language, pip, tracks]);
    return text;
}
