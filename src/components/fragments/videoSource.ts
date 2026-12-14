import type { VideoPlayerProps } from "props/extensions/VideoPlayer";

export const HLS_MIME_TYPE = "application/vnd.apple.mpegurl";

export function resolveVideoSourceType(src: string, type: VideoPlayerProps["sourceType"]) {
    if (type === "native" || type === "hls") return type;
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
