import { useEffect, useLayoutEffect, useRef, useState } from "react";

/** Button clicks and Dash commands share a lock. Never publish a stale image after a render revision. */
export function useImageExport<T extends object>(
    settings: boolean | T | undefined,
    request: (T & { requestId: string | number }) | undefined,
    revision: string,
    render: (config: Partial<T>, current: () => boolean) => Promise<void>
) {
    const [exportRevision, setExportRevision] = useState<string | null>(null);
    const active = useRef<AbortController | null>(null);
    const lastRequest = useRef<string | number | undefined>(undefined);

    useLayoutEffect(() => {
        return () => {
            active.current?.abort();
            active.current = null;
        };
    }, [revision]);

    const start = (command?: T) => {
        if (active.current && !command) return;
        active.current?.abort();
        const controller = new AbortController();
        active.current = controller;
        setExportRevision(revision);
        const config = Object.assign({}, settings || {}, command);
        const current = () => !controller.signal.aborted;
        void render(config, current)
            .catch((error) => {
                if (current()) console.error("Image export failed", error);
            })
            .finally(() => {
                if (!current()) return;
                active.current = null;
                setExportRevision(null);
            });
    };

    // Chart and Infographic initialize their runtimes in earlier passive effects.
    useEffect(() => {
        if (request?.requestId == null || lastRequest.current === request.requestId) return;
        // Defer until mount effects settle, including React StrictMode's setup/cleanup cycle.
        let cancelled = false;
        queueMicrotask(() => {
            if (cancelled) return;
            lastRequest.current = request.requestId;
            start(request);
        });
        return () => {
            cancelled = true;
        };
    });

    return { exporting: exportRevision === revision, exportImage: () => start() };
}
