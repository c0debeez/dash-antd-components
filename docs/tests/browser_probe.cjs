const { spawn } = require("node:child_process");

const [chrome, url, profile, resultId] = process.argv.slice(2);
const browser = spawn(
    chrome,
    [
        "--headless",
        "--no-sandbox",
        "--disable-dev-shm-usage",
        "--disable-gpu",
        "--disable-background-timer-throttling",
        "--disable-renderer-backgrounding",
        "--disable-backgrounding-occluded-windows",
        "--remote-debugging-pipe",
        `--user-data-dir=${profile}`,
        url,
    ],
    { stdio: ["ignore", "ignore", "ignore", "pipe", "pipe"] }
);
let nextId = 0;
let buffer = "";
const pending = new Map();
browser.stdio[4].setEncoding("utf8");
browser.stdio[4].on("data", (chunk) => {
    buffer += chunk;
    let end;
    while ((end = buffer.indexOf("\0")) >= 0) {
        const message = JSON.parse(buffer.slice(0, end));
        buffer = buffer.slice(end + 1);
        const request = pending.get(message.id);
        if (!request) continue;
        pending.delete(message.id);
        clearTimeout(request.timeout);
        if (message.error) request.reject(new Error(JSON.stringify(message.error)));
        else request.resolve(message.result);
    }
});
browser.on("exit", (code, signal) => {
    for (const request of pending.values()) {
        clearTimeout(request.timeout);
        request.reject(new Error(`Chrome exited: ${code}/${signal}`));
    }
    pending.clear();
});

function command(method, params = {}, sessionId) {
    const id = ++nextId;
    return new Promise((resolve, reject) => {
        const timeout = setTimeout(() => {
            pending.delete(id);
            reject(new Error(`Chrome command timed out: ${method}`));
        }, 10000);
        pending.set(id, { resolve, reject, timeout });
        browser.stdio[3].write(JSON.stringify({ id, method, params, sessionId }) + "\0");
    });
}

async function run() {
    try {
        const { targetInfos } = await command("Target.getTargets");
        const { targetId } = targetInfos.find((target) => target.type === "page");
        const { sessionId } = await command("Target.attachToTarget", { targetId, flatten: true });
        const deadline = Date.now() + 30000;
        while (Date.now() < deadline) {
            const response = await command(
                "Runtime.evaluate",
                {
                    expression: `document.getElementById(${JSON.stringify(resultId)})?.textContent`,
                    returnByValue: true,
                },
                sessionId
            );
            if (response.exceptionDetails) throw new Error(JSON.stringify(response.exceptionDetails));
            if (response.result.value) {
                process.stdout.write(response.result.value + "\n");
                return;
            }
            await new Promise((resolve) => setTimeout(resolve, 50));
        }
        const diagnostic = await command(
            "Runtime.evaluate",
            {
                expression: "JSON.stringify({url:location.href,state:window.pythonProbeState,text:document.body?.innerText.slice(0,4000)})",
                returnByValue: true,
            },
            sessionId
        );
        throw new Error(`Browser did not finish the interaction probe: ${diagnostic.result.value}`);
    } finally {
        if (browser.exitCode === null && browser.signalCode === null) {
            try {
                await command("Browser.close");
            } catch (error) {
                browser.kill();
                throw error;
            }
        }
    }
}

run().catch((error) => {
    console.error(error);
    process.exitCode = 1;
});
