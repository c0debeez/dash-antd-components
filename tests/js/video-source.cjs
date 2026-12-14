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
