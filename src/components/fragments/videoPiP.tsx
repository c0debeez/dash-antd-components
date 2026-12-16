import React, { useLayoutEffect, useRef, useState } from "react";
import { createPortal } from "react-dom";

type DocumentPiP = {
    requestWindow: (options: { width: number; height: number }) => Promise<Window>;
};

const api =
    typeof window !== "undefined" && window.top === window
        ? (window as Window & { documentPictureInPicture?: DocumentPiP }).documentPictureInPicture
        : undefined;

// Keep React's delegated event listeners and the same media element when changing documents.
export function useVideoPiP(
    media: HTMLVideoElement | null,
    enabled: boolean,
    hasControls: boolean,
    fail: (message: string) => void
) {
    const [host] = useState(() => {
        if (!api) return null;
        const el = document.createElement("div");
        el.style.display = "contents";
        return el;
    });
    const anchor = useRef<HTMLDivElement>(null);
    const session = useRef<{ close: () => void } | null>(null);
    const pending = useRef<symbol | null>(null);
    const [inWindow, setInWindow] = useState(false);

    useLayoutEffect(() => {
        if (host && !host.parentNode) anchor.current?.append(host);
        return () => {
            pending.current = null;
            session.current?.close();
        };
    }, [host, media, enabled, hasControls]);

    const toggle = async () => {
        if (!media || !enabled || pending.current) return;
        if (session.current) return session.current.close();
        const request = Symbol();
        pending.current = request;
        let popup: Window | undefined;
        try {
            if (document.pictureInPictureElement === media) {
                await document.exitPictureInPicture();
                return;
            }
            const parent = anchor.current;
            if (!host || !api || !parent || !hasControls) {
                await media.requestPictureInPicture();
                return;
            }
            const ratio = media.videoWidth / media.videoHeight || 16 / 9;
            const win = await api.requestWindow({ width: 480, height: Math.round(480 / ratio) });
            popup = win;
            if (pending.current !== request || !parent.isConnected || win.closed) return win.close();
            const doc = win.document;
            for (const style of document.querySelectorAll('style, link[rel="stylesheet"]')) {
                doc.head.append(style.cloneNode(true));
            }
            doc.body.style.cssText = "margin:0;background:#000";
            doc.documentElement.lang = document.documentElement.lang;
            const inherited = getComputedStyle(parent);
            doc.body.style.direction = inherited.direction;
            for (const key of inherited) {
                if (key.startsWith("--")) doc.body.style.setProperty(key, inherited.getPropertyValue(key));
            }
            const restore = () => {
                win.removeEventListener("pagehide", restore);
                session.current = null;
                parent.append(host);
                parent.style.cssText = "display:contents";
                setInWindow(false);
                media.dispatchEvent(new Event("dacpipchange"));
            };
            session.current = {
                close: () => {
                    restore();
                    win.close();
                },
            };
            win.addEventListener("pagehide", restore);
            parent.style.cssText =
                "display:block;height:" + host.firstElementChild?.getBoundingClientRect().height + "px";
            doc.body.append(host);
            setInWindow(true);
            media.dispatchEvent(new Event("dacpipchange"));
        } catch {
            popup?.close();
            if (pending.current === request) fail("Picture-in-picture unavailable");
        } finally {
            if (pending.current === request) pending.current = null;
        }
    };

    const native = document.pictureInPictureEnabled && media?.requestPictureInPicture;
    return {
        inWindow,
        togglePiP: enabled && media && ((api && hasControls) || native) ? toggle : undefined,
        render: (player: React.ReactElement) =>
            host ? (
                <div ref={anchor} style={{ display: "contents" }}>
                    {createPortal(player, host)}
                </div>
            ) : (
                player
            ),
    };
}
