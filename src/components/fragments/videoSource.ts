import type { VideoProps } from "props/extensions/Video";

export const HLS_MIME_TYPE = "application/vnd.apple.mpegurl";

export function resolveVideoSourceType(src: string, type: VideoProps["sourceType"], mime?: string) {
    if (type === "native" || type === "hls") return type;
    const format = mime?.split(";")[0].trim().toLowerCase();
    if (format && /^(application|audio)\/(vnd\.apple\.|x-)?mpegurl$/.test(format)) return "hls";
    if (format === "application/dash+xml") return "unsupported";
    if (/^(blob|data):/i.test(src)) return "native";
    let path: string;
    try {
        path = new URL(src, "https://video.invalid/").pathname.toLowerCase();
    } catch {
        return "native";
    }
    if (path.endsWith(".m3u8")) return "hls";
    if (path.endsWith(".mpd")) return "unsupported";
    return "native";
}

export function videoCandidates(sources: VideoProps["sources"], src?: string, sourceType?: VideoProps["sourceType"]) {
    const probe = document.createElement("video");
    const list = [...(sources ?? [])];
    if (src) list.push({ src, sourceType });
    const result: { src: string; engine: "native" | "hls" }[] = [];
    for (const item of list) {
        if (!item.src) continue;
        const mode = resolveVideoSourceType(item.src, item.sourceType, item.type);
        if (mode === "hls") {
            if (probe.canPlayType(HLS_MIME_TYPE)) result.push({ src: item.src, engine: "native" });
            result.push({ src: item.src, engine: "hls" });
        } else if (mode === "native" && (!item.type || probe.canPlayType(item.type))) {
            result.push({ src: item.src, engine: "native" });
        }
    }
    const error =
        !list.length || result.length
            ? undefined
            : list.every((item) => resolveVideoSourceType(item.src, item.sourceType, item.type) === "unsupported")
              ? "MPEG-DASH is not supported. Use a video file or HLS playlist."
              : "No playable video source.";
    return { candidates: result, error };
}
