import { useCallback, useEffect, useRef } from "react";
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

    eventsRef.current = events;
    setPropsRef.current = setProps;

    useEffect(
        () => () => {
            debounceTimersRef.current.forEach(clearTimeout);
            debounceTimersRef.current.clear();
        },
        []
    );

    const emitNow = useCallback(
        (name: string, category: EventCategory, detail: unknown) => {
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
                    ...(detail === undefined ? {} : { detail }),
                } satisfies DashEventData,
            });
        },
        [source]
    );

    const emit = useCallback(
        (name: string, category: EventCategory, detail?: unknown) => {
            const subscription = getEventSubscription(eventsRef.current, name);
            if (!subscription) return;

            const debounce = normalizeDelay(subscription.debounce);
            if (debounce) {
                const pending = debounceTimersRef.current.get(name);
                if (pending) clearTimeout(pending);
                debounceTimersRef.current.set(
                    name,
                    setTimeout(() => {
                        debounceTimersRef.current.delete(name);
                        emitNow(name, category, detail);
                    }, debounce)
                );
                return;
            }

            const throttle = normalizeDelay(subscription.throttle);
            const previous = lastEmittedRef.current.get(name) ?? 0;
            if (throttle && Date.now() - previous < throttle) return;
            emitNow(name, category, detail);
        },
        [emitNow]
    );

    const getOptions = useCallback((name: string) => getEventSubscription(eventsRef.current, name), []);

    return { emit, getOptions };
};
