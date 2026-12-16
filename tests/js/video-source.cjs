const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");

const { outputText } = ts.transpileModule(fs.readFileSync("src/components/fragments/videoSource.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS },
});
const context = { exports: {}, URL };
vm.runInNewContext(outputText, context);
const { resolveVideoSourceType } = context.exports;

for (const [src, type] of [
    ["/file.webm", "native"],
    ["https://file.m3u8", "native"],
    ["https://example.org/file?playlist=.m3u8", "native"],
    ["blob:https://example.org/file.m3u8", "native"],
    ["data:video/mp4,file.m3u8", "native"],
    ["//example.org/LIVE.M3U8?key=a#time", "hls"],
    ["relative/stream.m3u8", "hls"],
    ["/manifest.MPD?key=a", "unsupported"],
]) {
    assert.equal(resolveVideoSourceType(src, "auto"), type, src);
}
assert.equal(resolveVideoSourceType("/stream", "hls"), "hls");
assert.equal(resolveVideoSourceType("/stream.m3u8", "native"), "native");
const { videoCandidates } = context.exports;
const probe = { canPlayType: () => "" };
context.document = { createElement: () => probe };
const hls = { src: "/stream", type: "application/vnd.apple.mpegurl; charset=utf-8" };
const invalid = { src: "/invalid", type: "video/unsupported" };
assert.equal(videoCandidates([invalid]).error, "No playable video source.");
assert.equal(videoCandidates([]).error, undefined);
assert.equal(videoCandidates([invalid, hls], "/movie.mp4").candidates.map(c => c.engine).join(), "hls,native");
probe.canPlayType = () => "maybe";
const playback = videoCandidates([hls], "/movie.mp4").candidates;
assert.equal(playback.map(c => c.engine).join(), "native,hls,native");
assert.equal(playback.map(c => c.src).join(), "/stream,/stream,/movie.mp4");
