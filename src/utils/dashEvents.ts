import { useCallback, useEffect, useLayoutEffect, useRef } from "react";
import type { DashEventData, EventCategory, EventSubscriptionOptions, EventSubscriptions } from "props/shared/events";

type SetProps = ((props: Record<string, unknown>) => void) | undefined;

const normalizeDelay = (value: unknown) =>
    typeof value === "number" && Number.isFinite(value) && value > 0 ? value : 0;

export const getEventSubscription = (
    events: EventSubscriptions | undefined,
    name: string
): EventSubscriptionOptions | null => {
    if (Array.isArray(events)) return events.includes(name) ? {} : null;
    const subscription = events?.[name];
    if (subscription === true) return {};
    if (!subscription || typeof subscription !== "object") return null;
    return subscription;
};

/** Publish subscribed runtime events through one stable Dash event envelope. */
export const useDashEventPublisher = (
    source: DashEventData["source"],
    events: EventSubscriptions | undefined,
    setProps: SetProps
) => {
    const eventsRef = useRef(events);
    const setPropsRef = useRef(setProps);
    const sequenceRef = useRef(0);
    const lastEmittedRef = useRef(new Map<string, number>());
    const debounceTimersRef = useRef(new Map<string, ReturnType<typeof setTimeout>>());

    useLayoutEffect(() => {
        eventsRef.current = events;
        setPropsRef.current = setProps;
    }, [events, setProps]);

    useEffect(() => {
        debounceTimersRef.current.forEach((timer, name) => {
            if (!getEventSubscription(events, name)) {
                clearTimeout(timer);
                debounceTimersRef.current.delete(name);
            }
        });
    }, [events]);

    const cancelPending = useCallback((name: string) => {
        const timer = debounceTimersRef.current.get(name);
        if (timer !== undefined) clearTimeout(timer);
        debounceTimersRef.current.delete(name);
    }, []);

    const reset = useCallback(() => {
        debounceTimersRef.current.forEach(clearTimeout);
        debounceTimersRef.current.clear();
        lastEmittedRef.current.clear();
    }, []);

    useEffect(() => reset, [reset]);

    const emitNow = useCallback(
        (name: string, category: EventCategory, detail: unknown, createDetail?: () => unknown) => {
            if (!getEventSubscription(eventsRef.current, name) || !setPropsRef.current) return;
            const resolvedDetail = createDetail ? createDetail() : detail;
            if (createDetail && resolvedDetail === undefined) return;
            sequenceRef.current += 1;
            lastEmittedRef.current.set(name, Date.now());
            setPropsRef.current?.({
                eventData: {
                    schemaVersion: 1,
                    source,
                    name,
                    category,
                    sequence: sequenceRef.current,
                    timestamp: Date.now(),
                    ...(resolvedDetail === undefined ? {} : { detail: resolvedDetail }),
                } satisfies DashEventData,
            });
        },
        [source]
    );

    const emit = useCallback(
        (name: string, category: EventCategory, detail?: unknown, createDetail?: () => unknown) => {
            const subscription = getEventSubscription(eventsRef.current, name);
            if (!subscription || !setPropsRef.current) return;

            const debounce = normalizeDelay(subscription.debounce);
            cancelPending(name);
            if (debounce) {
                debounceTimersRef.current.set(
                    name,
                    setTimeout(() => {
                        debounceTimersRef.current.delete(name);
                        emitNow(name, category, detail, createDetail);
                    }, debounce)
                );
                return;
            }

            const throttle = normalizeDelay(subscription.throttle);
            const previous = lastEmittedRef.current.get(name);
            if (throttle && previous !== undefined && Date.now() - previous < throttle) return;
            emitNow(name, category, detail, createDetail);
        },
        [emitNow, cancelPending]
    );

    const getOptions = useCallback((name: string) => getEventSubscription(eventsRef.current, name), []);
    const emitLazy = useCallback(
        (name: string, category: EventCategory, createDetail: () => unknown) =>
            emit(name, category, undefined, createDetail),
        [emit]
    );

    return { emit, emitLazy, getOptions, reset, cancelPending };
};
