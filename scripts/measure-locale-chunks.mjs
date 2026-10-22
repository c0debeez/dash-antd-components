import { existsSync, readFileSync, readdirSync } from "node:fs";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";
import { gzipSync } from "node:zlib";

const root = resolve(dirname(fileURLToPath(import.meta.url)), "..");
const args = process.argv.slice(2);
let comparisonDirectory;
let json = false;

for (let index = 0; index < args.length; index += 1) {
    if (args[index] === "--json") {
        json = true;
        continue;
    }
    if (args[index] === "--compare") {
        const directory = args[index + 1];
        if (!directory || directory.startsWith("--")) {
            throw new Error("--compare requires a build directory");
        }
        comparisonDirectory = resolve(directory);
        index += 1;
        continue;
    }
    throw new Error(`Unknown argument at position ${index + 1}: ${args[index]}`);
}

const summarize = (directory, pattern) => {
    const files = readdirSync(directory).filter((name) => pattern.test(name));
    return files.reduce(
        (result, name) => {
            const content = readFileSync(join(directory, name));
            result.count += 1;
            result.bytes += content.length;
            result.gzipBytes += gzipSync(content).length;
            return result;
        },
        { count: 0, bytes: 0, gzipBytes: 0 }
    );
};

const measure = (directory) => {
    if (!existsSync(directory)) {
        throw new Error(`Build directory does not exist: ${directory}`);
    }
    const antDesign = summarize(directory, /^async-locale-[a-z-]+\.js$/);
    const media = summarize(directory, /^async-media-locale-[a-z-]+\.js$/);
    return {
        antDesign,
        media,
        total: {
            count: antDesign.count + media.count,
            bytes: antDesign.bytes + media.bytes,
            gzipBytes: antDesign.gzipBytes + media.gzipBytes,
        },
    };
};

const current = measure(join(root, "dash_antd_components"));
const comparison = comparisonDirectory ? measure(comparisonDirectory) : undefined;

if (json) {
    console.log(JSON.stringify({ current, comparison }, null, 2));
} else {
    const print = (label, result) => {
        console.log(
            `${label}: ${result.total.count} chunks, ${result.total.bytes} bytes, ${result.total.gzipBytes} gzip bytes`
        );
        console.log(`  Ant Design/Day.js: ${result.antDesign.count} chunks, ${result.antDesign.gzipBytes} gzip bytes`);
        console.log(`  Standalone Video.js: ${result.media.count} chunks, ${result.media.gzipBytes} gzip bytes`);
    };
    print("Current", current);
    if (comparison) {
        print("Comparison", comparison);
        console.log(
            `Difference: ${comparison.total.count - current.total.count} chunks, ` +
                `${comparison.total.gzipBytes - current.total.gzipBytes} gzip bytes`
        );
    }
}
