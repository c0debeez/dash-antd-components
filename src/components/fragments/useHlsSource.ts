import { useEffect, useRef } from "react";
import type Hls from "hls.js";

export function useHlsSource(video: HTMLVideoElement | null, src: string | undefined, load: boolean, fail: () => void) {
    const failure = useRef(fail);
    failure.current = fail;
    const request = useRef<() => void>();

    useEffect(() => {
        if (!video || !src || !video.isConnected) return;
        let disposed = false;
        let instance: Hls | undefined;
        let requested = false;
        let recovered = false;
        const stop = () => {
            if (disposed) return;
            disposed = true;
            video.removeEventListener("play", start);
            instance?.destroy();
        };
        const unavailable = () => {
            if (disposed) return;
            stop();
            failure.current();
        };
        const start = () => {
            if (requested || disposed) return;
            requested = true;
            void import(/* webpackChunkName: "async-video-hls" */ "hls.js")
                .then(({ default: Hls }) => {
                    if (disposed) return;
                    if (!Hls.isSupported()) return unavailable();
                    const hls = new Hls();
                    instance = hls;
                    hls.on(Hls.Events.ERROR, (_, data) => {
                        // Hls.js retries transient network errors before reporting a fatal error.
                        if (disposed || !data.fatal) return;
                        if (data.type === Hls.ErrorTypes.MEDIA_ERROR && !recovered) {
                            recovered = true;
                            hls.recoverMediaError();
                        } else unavailable();
                    });
                    hls.loadSource(src);
                    hls.attachMedia(video);
                })
                .catch(unavailable);
        };
        request.current = start;
        video.addEventListener("play", start);
        return () => {
            request.current = undefined;
            stop();
        };
    }, [video, src]);

    useEffect(() => {
        if (load) request.current?.();
    }, [video, src, load]);
}
