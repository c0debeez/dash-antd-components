import React, { useEffect, useRef, useState } from "react";
import theme from "antd/es/theme";
import type { AudioWaveformProps, AudioSpectrumProps } from "props/extensions/Audio";
import { useResizeObserver } from "utils/useResizeObserver";
import { type Part, slot, seek, usePlayer, disposeAudioGraph } from "./mediaContext";
import { AudioTimeline } from "./AudioControls";

type Wave = Part<AudioWaveformProps>;
type Spectrum = Part<AudioSpectrumProps>;
type Draw = (ctx: CanvasRenderingContext2D, width: number, height: number) => void;
function useCanvas(media: HTMLMediaElement | null | undefined, draw: Draw, fps: number, enabled = true) {
    const ref = useRef<HTMLCanvasElement>(null);
    const render = useRef(draw);
    render.current = draw;
    const [visible, setVisible] = useState(true);
    const paint = () => {
        const el = ref.current,
            ctx = el?.getContext("2d");
        if (!el || !ctx) return;
        const w = el.clientWidth,
            h = el.clientHeight;
        if (!w || !h) return;
        const dpr = window.devicePixelRatio || 1;
        if (el.width !== Math.round(w * dpr) || el.height !== Math.round(h * dpr)) {
            el.width = Math.round(w * dpr);
            el.height = Math.round(h * dpr);
        }
        ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        ctx.clearRect(0, 0, w, h);
        render.current(ctx, w, h);
    };
    useResizeObserver(() => ref.current, paint, [enabled], enabled);
    useEffect(() => {
        paint();
    });
    useEffect(() => {
        if (!enabled || !ref.current || typeof IntersectionObserver === "undefined") return;
        const observer = new IntersectionObserver(([entry]) => setVisible(entry.isIntersecting));
        observer.observe(ref.current);
        return () => observer.disconnect();
    }, [enabled]);
    useEffect(() => {
        if (!media || !enabled || !visible) return;
        let frame = 0,
            last = 0;
        const tick = (now: number) => {
            if (now - last >= 1000 / Math.max(1, Math.min(fps, 60)) - 1) {
                paint();
                last = now;
            }
            frame = requestAnimationFrame(tick);
        };
        const sync = () => {
            cancelAnimationFrame(frame);
            paint();
            if (!media.paused && !media.ended && !document.hidden) frame = requestAnimationFrame(tick);
        };
        const events = ["play", "pause", "ended", "seeked", "loadedmetadata"];
        events.forEach((name) => media.addEventListener(name, sync));
        document.addEventListener("visibilitychange", sync);
        sync();
        return () => {
            events.forEach((name) => media.removeEventListener(name, sync));
            document.removeEventListener("visibilitychange", sync);
            cancelAnimationFrame(frame);
        };
        // paint reads the latest drawing options through render.
    }, [media, enabled, visible, fps]);
    return ref;
}

function plot(
    ctx: CanvasRenderingContext2D,
    w: number,
    h: number,
    values: ArrayLike<number>,
    p: Wave | Spectrum,
    mirror: boolean
) {
    const count = Math.min(values.length, Math.ceil(w));
    const step = w / count,
        gap = Math.max(0, p.barGap ?? 2);
    const width = Math.max(1, Math.min(("barWidth" in p ? p.barWidth : undefined) ?? step, step - gap));
    ctx.beginPath();
    for (let i = 0; i < count; i++) {
        const value = Math.min(1, Math.abs(values[Math.floor((i * values.length) / count)]));
        const height = Math.max(1, value * h);
        const x = step * (i + 0.5);
        if (p.type === "line") ctx.lineTo(x, mirror ? (h - height) / 2 : h - height);
        else
            ctx.roundRect(
                x - width / 2,
                mirror ? (h - height) / 2 : h - height,
                width,
                height,
                Math.max(0, p.barRadius ?? 2)
            );
    }
    if (p.type === "line") {
        ctx.strokeStyle = ctx.fillStyle;
        ctx.lineWidth = 1.5;
        ctx.stroke();
        if (mirror) {
            ctx.save();
            ctx.translate(0, h);
            ctx.scale(1, -1);
            ctx.beginPath();
            for (let i = 0; i < count; i++)
                ctx.lineTo(
                    step * (i + 0.5),
                    (h * (1 - Math.min(1, Math.abs(values[Math.floor((i * values.length) / count)])))) / 2
                );
            ctx.stroke();
            ctx.restore();
        }
    } else ctx.fill();
}

// Bound both compressed downloads and PCM duration; cache only reduced samples.
const waveCache = new Map<string, Float32Array>();
async function waveform(media: HTMLMediaElement, count: number, signal: AbortSignal, peaksUrl?: string) {
    const url = peaksUrl || media.currentSrc || media.src;
    const key = JSON.stringify([url, media.crossOrigin, peaksUrl ? 0 : count]);
    const cached = waveCache.get(key);
    if (cached) return cached;
    const res = await fetch(url, {
        signal,
        credentials: media.crossOrigin === "use-credentials" ? "include" : "same-origin",
    });
    if (!res.ok) throw Error("Audio unavailable");
    const limit = peaksUrl ? 2 * 1024 * 1024 : 32 * 1024 * 1024;
    if (!res.body || Number(res.headers.get("content-length")) > limit) {
        await res.body?.cancel();
        throw Error("Waveform too large");
    }
    const reader = res.body.getReader();
    const chunks: BlobPart[] = [];
    let size = 0;
    for (;;) {
        const { done, value } = await reader.read();
        if (done) break;
        size += value.byteLength;
        if (size > limit) {
            await reader.cancel();
            throw Error("Waveform too large");
        }
        chunks.push(value);
    }
    const blob = new Blob(chunks);
    let peaks: Float32Array;
    if (peaksUrl) {
        const values: unknown = JSON.parse(await blob.text());
        if (!Array.isArray(values) || !values.length || values.length > 65536 || !values.every(Number.isFinite))
            throw Error("Invalid peaks");
        peaks = Float32Array.from(values);
    } else {
        peaks = await decode(await blob.arrayBuffer(), count, signal);
    }
    if (!signal.aborted && url.length < 4096 && !res.headers.get("cache-control")?.includes("no-store")) {
        if (waveCache.size >= 16) waveCache.delete(waveCache.keys().next().value!);
        waveCache.set(key, peaks);
    }
    return peaks;
}

async function decode(data: ArrayBuffer, count: number, signal: AbortSignal) {
    signal.throwIfAborted();
    const decoded = await new OfflineAudioContext(1, 1, 22050).decodeAudioData(data);
    signal.throwIfAborted();
    const peaks = new Float32Array(count);
    for (let c = 0; c < decoded.numberOfChannels; c++) {
        const channel = decoded.getChannelData(c);
        for (let i = 0; i < channel.length; i++) {
            const bin = Math.floor((i * count) / channel.length);
            peaks[bin] = Math.max(peaks[bin], Math.abs(channel[i]));
        }
    }
    return peaks;
}

export function AudioWaveform(p: Wave) {
    const a = usePlayer("durationchange timeupdate seeked");
    const media = a?.media;
    const { token } = theme.useToken();
    const peaksUrl = p.peaksUrl ?? a?.active?.peaksUrl;
    const duration = peaksUrl ? undefined : media?.duration;
    const [decoded, setDecoded] = useState<Float32Array | null>();
    useEffect(() => {
        setDecoded(undefined);
        if (!media || p.peaks?.length) return;
        if (!peaksUrl) {
            const limit = p.maxDecodeDuration ?? 600;
            if (limit <= 0 || (duration != null && duration > limit)) {
                setDecoded(null);
                return;
            }
            // Wait for metadata so preload="none" never causes an eager audio fetch.
            if (!duration || !Number.isFinite(duration)) return;
        }
        const controller = new AbortController();
        const { signal } = controller;
        void waveform(media, Math.max(1, Math.min(8192, Math.round(p.samples ?? 512))), signal, peaksUrl)
            .then((values) => {
                if (!signal.aborted) setDecoded(values);
            })
            .catch(() => {
                if (!signal.aborted) setDecoded(null);
            });
        return () => controller.abort();
    }, [media, p.samples, p.peaks?.length, peaksUrl, duration, p.maxDecodeDuration]);
    const peaks = p.peaks?.length ? p.peaks : decoded;
    const active = !!(
        media &&
        a &&
        !a.disabled &&
        !p.disabled &&
        p.interactive !== false &&
        Number.isFinite(media.duration)
    );
    const ref = useCanvas(
        media,
        (ctx, w, h) => {
            if (!a || !media || !peaks) return;
            const pos = media.duration ? (media.currentTime / media.duration) * w : 0;
            const color = p.progressColor ?? a.color;
            const grad = ctx.createLinearGradient(0, 0, w, 0);
            const ratio = Math.max(0, Math.min(1, pos / w));
            grad.addColorStop(ratio, color);
            grad.addColorStop(ratio, p.color ?? token.colorTextQuaternary);
            ctx.fillStyle = grad;
            plot(ctx, w, h, peaks, p, p.mirror ?? true);
            if (p.showCursor !== false) {
                ctx.fillStyle = color;
                ctx.fillRect(pos, 0, 1.5, h);
            }
        },
        60,
        !!a && peaks !== null
    );
    if (!a) return null;
    if (peaks === null) return <AudioTimeline {...slot(a, "waveform", p)} disabled={!active} />;
    const jump = (e: React.PointerEvent<HTMLCanvasElement>) => {
        if (!active || !media) return;
        const rect = e.currentTarget.getBoundingClientRect();
        seek(media, ((e.clientX - rect.left) / rect.width) * media.duration);
    };
    return (
        <canvas
            ref={ref}
            {...slot(a, "waveform", p, {
                display: "block",
                width: "100%",
                minWidth: 0,
                height: p.height ?? 64,
                cursor: active ? "pointer" : undefined,
                touchAction: active ? "pan-y" : undefined,
            })}
            role={p.role ?? (active ? "slider" : "img")}
            tabIndex={p.tabIndex ?? (active ? 0 : undefined)}
            aria-label={a.label("Waveform", "音频波形")}
            aria-valuemin={active ? 0 : undefined}
            aria-valuemax={active ? media?.duration : undefined}
            aria-valuenow={active ? media?.currentTime : undefined}
            aria-busy={!peaks}
            onPointerDown={(e) => {
                if (active && e.button === 0) {
                    e.currentTarget.setPointerCapture(e.pointerId);
                    jump(e);
                }
            }}
            onPointerMove={(e) => {
                if (e.currentTarget.hasPointerCapture(e.pointerId)) jump(e);
            }}
            onKeyDown={(e) => {
                if (!active || !media) return;
                const next: Record<string, number> = {
                    Home: 0,
                    End: media.duration,
                    ArrowLeft: media.currentTime - 5,
                    ArrowRight: media.currentTime + 5,
                };
                if (Object.prototype.hasOwnProperty.call(next, e.key)) {
                    e.preventDefault();
                    seek(media, next[e.key]);
                }
            }}
        />
    );
}

const graphs = new WeakMap<HTMLMediaElement, MediaElementAudioSourceNode>();
let sharedContext: AudioContext | undefined;
let users = 0;

function acquireContext(media: HTMLMediaElement) {
    if (!sharedContext || sharedContext.state === "closed") sharedContext = new AudioContext();
    const context = sharedContext;
    if (!disposeAudioGraph.has(media)) {
        users++;
        disposeAudioGraph.set(media, () => {
            graphs.get(media)?.disconnect();
            graphs.delete(media);
            disposeAudioGraph.delete(media);
            if (--users === 0) {
                sharedContext = undefined;
                void context.close().catch(() => {});
            }
        });
    }
    return context;
}

export function AudioSpectrum(p: Spectrum) {
    const a = usePlayer();
    const media = a?.media;
    const read = useRef<() => Float32Array>();
    useEffect(() => {
        if (!media || !window.AudioContext) return;
        let analyser: AnalyserNode | undefined;
        let source: MediaElementAudioSourceNode | undefined;
        let cancelled = false;
        const start = async () => {
            // Never route an opaque remote response into Web Audio: it would silence playback.
            if (!media.crossOrigin && new URL(media.currentSrc || media.src, location.href).origin !== location.origin)
                return;
            try {
                const context = acquireContext(media);
                // Routing is irreversible for this element. Keep native playback until resume succeeds.
                if (context.state === "suspended") await context.resume();
                if (cancelled || media.paused || analyser || context.state !== "running") return;
                source = graphs.get(media);
                if (!source) {
                    source = context.createMediaElementSource(media);
                    source.connect(context.destination);
                    graphs.set(media, source);
                }
                analyser = context.createAnalyser();
                const fft = p.fftSize ?? 256;
                analyser.fftSize = fft >= 32 && fft <= 32768 && Number.isInteger(Math.log2(fft)) ? fft : 256;
                analyser.smoothingTimeConstant = Math.min(1, Math.max(0, p.smoothing ?? 0.8));
                source.connect(analyser);
                const bins = new Uint8Array(analyser.frequencyBinCount);
                const bars = new Float32Array(Math.max(1, Math.min(bins.length, p.barCount ?? 48)));
                read.current = () => {
                    analyser?.getByteFrequencyData(bins);
                    bars.fill(0);
                    for (let i = 0; i < bins.length; i++) {
                        const index = Math.floor((i * bars.length) / bins.length);
                        bars[index] = Math.max(bars[index], bins[i] / 255);
                    }
                    return bars;
                };
            } catch {
                read.current = undefined;
            }
        };
        if (!media.paused) start();
        media.addEventListener("playing", start);
        return () => {
            cancelled = true;
            media.removeEventListener("playing", start);
            if (analyser && source && source.context.state !== "closed") source.disconnect(analyser);
            read.current = undefined;
        };
    }, [media, p.fftSize, p.smoothing, p.barCount]);
    const ref = useCanvas(
        media,
        (ctx, w, h) => {
            if (!a || media?.paused || !read.current) return;
            const color = p.color ?? a.color;
            if (p.colorMode === "gradient") {
                const grad = ctx.createLinearGradient(0, 0, 0, h);
                const stops = p.gradient?.length ? p.gradient : [color, "transparent"];
                stops.forEach((v, i) => grad.addColorStop(i / Math.max(1, stops.length - 1), v));
                ctx.fillStyle = grad;
            } else ctx.fillStyle = color;
            plot(ctx, w, h, read.current(), p, !!p.mirror);
        },
        p.fps ?? 30,
        !!a
    );
    return a ? (
        <canvas
            ref={ref}
            aria-hidden="true"
            {...slot(a, "spectrum", p, { display: "block", width: "100%", minWidth: 0, height: p.height ?? 80 })}
        />
    ) : null;
}
