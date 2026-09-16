let loading: Promise<void> | undefined;

export class TiandituLoadError extends Error {
    constructor() {
        super("Tianditu SDK could not be loaded. Check network access and the browser API key.");
        this.name = "TiandituLoadError";
    }
}

const ready = () => {
    const sdk = (window as Window & { T?: { Map?: unknown; LngLat?: unknown } }).T;
    return typeof sdk?.Map === "function" && typeof sdk?.LngLat === "function";
};

/** The upstream loader resolves on download failure and then accesses an undefined T. */
export function loadTianditu(token: unknown): Promise<void> {
    if (ready()) return Promise.resolve();
    if (loading) return loading;
    if (typeof token !== "string" || !token.trim()) return Promise.reject(new TiandituLoadError());

    loading = new Promise<void>((resolve, reject) => {
        const script = document.createElement("script");
        const url = new URL("https://api.tianditu.gov.cn/api");
        url.search = new URLSearchParams({ v: "4.0", tk: token.trim() }).toString();
        script.src = url.toString();
        script.async = true;
        let poll: ReturnType<typeof setInterval> | undefined;
        const finish = (success: boolean) => {
            clearTimeout(timeout);
            clearInterval(poll);
            script.onload = null;
            script.onerror = null;
            if (success) resolve();
            else {
                script.remove();
                reject(new TiandituLoadError());
            }
        };
        const timeout = setTimeout(() => finish(false), 30000);
        script.onload = () => {
            if (ready()) finish(true);
            // Some SDK responses bootstrap additional scripts before exposing T.Map.
            else
                poll = setInterval(() => {
                    if (ready()) finish(true);
                }, 50);
        };
        script.onerror = () => finish(false);
        document.head.appendChild(script);
    }).finally(() => {
        loading = undefined;
    });
    return loading;
}
