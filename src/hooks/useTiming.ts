import { useCallback, useEffect, useLayoutEffect, useRef } from "react";

export interface DebounceOptions {
    wait?: number;
}

export interface ThrottleOptions {
    wait?: number;
    leading?: boolean;
    trailing?: boolean;
}

export interface TimingControls<Args extends unknown[]> {
    run: (...args: Args) => void;
    cancel: () => void;
    flush: () => void;
}

/** Normalize a boolean-or-millisecond Dash debounce prop to a non-negative delay in ms. */
export const resolveDebounceWait = (debounce?: boolean | number, defaultWait = 300): number => {
    if (debounce === true) {
        return defaultWait;
    }
    if (typeof debounce === "number" && Number.isFinite(debounce) && debounce > 0) {
        return debounce;
    }
    return 0;
};

/**
 * Debounce a callback on the trailing edge while keeping its closure fresh.
 * When `wait <= 0`, executes synchronously with no `setTimeout` so browser
 * user-activation APIs (clipboard, fullscreen, `window.open`) are preserved.
 */
export function useDebouncedCallback<Args extends unknown[]>(
    fn: (...args: Args) => void,
    options: DebounceOptions = {}
): TimingControls<Args> {
    const wait = options.wait ?? 0;
    const fnRef = useRef(fn);
    const waitRef = useRef(wait);
    useLayoutEffect(() => {
        fnRef.current = fn;
        waitRef.current = wait;
    });

    const timerRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    const pendingArgsRef = useRef<Args | undefined>(undefined);

    const cancel = useCallback(() => {
        if (timerRef.current !== undefined) {
            clearTimeout(timerRef.current);
            timerRef.current = undefined;
        }
        pendingArgsRef.current = undefined;
    }, []);

    const flush = useCallback(() => {
        if (timerRef.current !== undefined) {
            clearTimeout(timerRef.current);
            timerRef.current = undefined;
            const args = pendingArgsRef.current;
            pendingArgsRef.current = undefined;
            if (args !== undefined) {
                fnRef.current(...args);
            }
        }
    }, []);

    const run = useCallback(
        (...args: Args) => {
            const delay = waitRef.current;
            if (!Number.isFinite(delay) || delay <= 0) {
                cancel();
                fnRef.current(...args);
                return;
            }
            if (timerRef.current !== undefined) {
                clearTimeout(timerRef.current);
            }
            pendingArgsRef.current = args;
            timerRef.current = setTimeout(() => {
                timerRef.current = undefined;
                const latestArgs = pendingArgsRef.current;
                pendingArgsRef.current = undefined;
                if (latestArgs !== undefined) {
                    fnRef.current(...latestArgs);
                }
            }, delay);
        },
        [cancel]
    );

    useEffect(() => cancel, [cancel]);

    return { run, cancel, flush };
}

/**
 * Throttle a callback with configurable leading/trailing execution and automatic
 * cleanup on unmount. Keeps the wrapped callback closure fresh via ref.
 */
export function useThrottledCallback<Args extends unknown[]>(
    fn: (...args: Args) => void,
    options: ThrottleOptions = {}
): TimingControls<Args> {
    const wait = options.wait ?? 0;
    const leading = options.leading ?? true;
    const trailing = options.trailing ?? true;

    const fnRef = useRef(fn);
    const optionsRef = useRef({ wait, leading, trailing });
    useLayoutEffect(() => {
        fnRef.current = fn;
        optionsRef.current = { wait, leading, trailing };
    });

    const timerRef = useRef<ReturnType<typeof setTimeout> | undefined>(undefined);
    const pendingArgsRef = useRef<Args | undefined>(undefined);
    const lastInvokeTimeRef = useRef<number | null>(null);

    const cancel = useCallback(() => {
        if (timerRef.current !== undefined) {
            clearTimeout(timerRef.current);
            timerRef.current = undefined;
        }
        pendingArgsRef.current = undefined;
        lastInvokeTimeRef.current = null;
    }, []);

    const flush = useCallback(() => {
        if (timerRef.current !== undefined) {
            clearTimeout(timerRef.current);
            timerRef.current = undefined;
            const args = pendingArgsRef.current;
            pendingArgsRef.current = undefined;
            if (args !== undefined) {
                lastInvokeTimeRef.current = Date.now();
                fnRef.current(...args);
            }
        }
    }, []);

    const run = useCallback(
        (...args: Args) => {
            const { wait: delay, leading: invokeLeading, trailing: invokeTrailing } = optionsRef.current;
            if (!Number.isFinite(delay) || delay <= 0) {
                cancel();
                fnRef.current(...args);
                return;
            }

            const now = Date.now();
            const lastInvoke = lastInvokeTimeRef.current;
            const elapsed = lastInvoke === null ? delay : now - lastInvoke;

            if (elapsed >= delay) {
                if (invokeLeading) {
                    if (timerRef.current !== undefined) {
                        clearTimeout(timerRef.current);
                        timerRef.current = undefined;
                    }
                    pendingArgsRef.current = undefined;
                    lastInvokeTimeRef.current = now;
                    fnRef.current(...args);
                    return;
                }
                if (invokeTrailing) {
                    pendingArgsRef.current = args;
                    if (timerRef.current === undefined) {
                        timerRef.current = setTimeout(() => {
                            timerRef.current = undefined;
                            const latestArgs = pendingArgsRef.current;
                            pendingArgsRef.current = undefined;
                            if (latestArgs !== undefined) {
                                lastInvokeTimeRef.current = Date.now();
                                fnRef.current(...latestArgs);
                            }
                        }, delay);
                    }
                }
                return;
            }

            if (invokeTrailing) {
                pendingArgsRef.current = args;
                if (timerRef.current === undefined) {
                    const remaining = Math.max(delay - elapsed, 0);
                    timerRef.current = setTimeout(() => {
                        timerRef.current = undefined;
                        const latestArgs = pendingArgsRef.current;
                        pendingArgsRef.current = undefined;
                        if (latestArgs !== undefined) {
                            lastInvokeTimeRef.current = Date.now();
                            fnRef.current(...latestArgs);
                        }
                    }, remaining);
                }
            }
        },
        [cancel]
    );

    useEffect(() => cancel, [cancel]);

    return { run, cancel, flush };
}
