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
    return summarize(directory, /^async-locale-[a-z-]+\.js$/);
};

const current = measure(join(root, "dash_antd_components"));
const comparison = comparisonDirectory ? measure(comparisonDirectory) : undefined;

if (json) {
    console.log(JSON.stringify({ current, comparison }, null, 2));
} else {
    const print = (label, result) => {
        console.log(
            `${label}: ${result.count} chunks, ${result.bytes} bytes, ${result.gzipBytes} gzip bytes`
        );
    };
    print("Current", current);
    if (comparison) {
        print("Comparison", comparison);
        console.log(
            `Difference: ${comparison.count - current.count} chunks, ` +
                `${comparison.gzipBytes - current.gzipBytes} gzip bytes`
        );
    }
}
