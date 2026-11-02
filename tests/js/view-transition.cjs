const assert = require("node:assert/strict");
const fs = require("node:fs");
const vm = require("node:vm");
const ts = require("typescript");

const compiled = ts.transpileModule(fs.readFileSync("src/utils/viewTransition.ts", "utf8"), {
    compilerOptions: { module: ts.ModuleKind.CommonJS },
}).outputText;
let flushing = false;
const context = {
    exports: {},
    require: () => ({
        flushSync(update) {
            flushing = true;
            try {
                update();
            } finally {
                flushing = false;
            }
        },
    }),
};
vm.runInNewContext(compiled, context);
const { registerViewTransition, runTransition } = context.exports;

async function main() {
    await assert.rejects(
        runTransition("missing", () => {}),
        /not mounted/
    );
    let calls = 0;
    let cancelled = 0;
    let release;
    const unregister = registerViewTransition("first", {
        async run(update) {
            update();
            await new Promise((resolve) => {
                release = resolve;
            });
        },
        cancel() {
            cancelled++;
            release?.();
        },
    });
    const first = runTransition("first", () => {
        assert.ok(flushing);
        calls++;
    });
    await Promise.resolve();
    const unregisterSecond = registerViewTransition("second", {
        async run(update) {
            update();
        },
        cancel() {},
    });
    const second = runTransition("second", () => {
        assert.ok(flushing);
        calls++;
    });
    await Promise.all([first, second]);
    assert.equal(cancelled, 1);
    assert.equal(calls, 2);
    const discarded = runTransition("second", () => {
        throw new Error("must not run");
    });
    unregisterSecond();
    await discarded;
    registerViewTransition("second", {
        async run(update) {
            update();
        },
        cancel() {},
    });
    await assert.rejects(
        runTransition("second", () => {
            throw new Error("update failed");
        }),
        /update failed/
    );
    await assert.rejects(
        runTransition("second", async () => {
            throw new Error("async failure");
        }),
        /synchronous/
    );
    await runTransition("second", () => {
        calls++;
    });
    assert.equal(calls, 3);
    unregister();
}
main().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
