export interface EventSubscriptionOptions {
    /** Minimum milliseconds between emitted events with the same name. */
    throttle?: number;
    /** Milliseconds to wait for an event stream to settle before emitting. */
    debounce?: number;
    /** Maximum number of records included in collection payloads. Defaults to 500. */
    maxItems?: number;
}

/** Event names to observe, or per-event delivery options. */
export type EventSubscriptions = string[] | Record<string, boolean | EventSubscriptionOptions>;

export type EventCategory = "pointer" | "selection" | "sort" | "filter" | "viewport" | "lifecycle" | "interaction";

/** Stable JSON-safe envelope shared by visualization event outputs. */
export interface DashEventData {
    /** Event schema version. */
    schemaVersion: 1;
    /** Component runtime that emitted the event. */
    source: "g2" | "s2" | "audio" | "video" | "grid-layout" | "scroll-area" | "jsonTree" | "jsonViewer";
    /** Original public event name. */
    name: string;
    /** Stable semantic category for cross-component event handling. */
    category: EventCategory;
    /** Monotonically increasing sequence number for this component instance. */
    sequence: number;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
    /** Component-specific JSON-safe event payload. */
    detail?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}
