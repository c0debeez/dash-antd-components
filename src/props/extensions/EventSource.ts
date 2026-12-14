import { DashBaseProps } from "props/shared/dash";
import type { JSONValue } from "props/shared/compound";

export type EventSourceStatus = "CONNECTING" | "CONNECTED" | "DISCONNECTED";

export interface EventSourceMessage {
    /** Event ID from the server-sent event stream */
    id?: string | null;
    /** Event name. Defaults to "message" for unnamed server-sent events */
    event?: string | null;
    /** Event payload as text */
    data: string | null;
    /** Timestamp in milliseconds when the message was received */
    timestamp: number;
    /** Monotonic receive sequence within this subscription */
    sequence?: number;
}

export interface EventSourceErrorEvent {
    /** Error name when available */
    name?: string;
    /** Error message when available */
    message?: string;
    /** Browser event type when available */
    type?: string;
    /** Timestamp in milliseconds when the error was observed */
    timestamp: number;
}

export interface EventSourceProps extends DashBaseProps {
    /** URL to connect to */
    url: string;
    /** Additional named events to receive alongside the default message event. Defaults to [] */
    events?: string[];
    /** Additional headers to send with the request */
    headers?: Record<string, string>;
    /**
     * Body to send with fetch-based SSE requests. Objects and lists are JSON encoded automatically.
     */
    body?: JSONValue;
    /** Whether to send credentials (cookies, authorization headers) with the request */
    withCredentials?: boolean;
    /** Whether to connect immediately on component mount. Defaults to true */
    immediate?: boolean;
    /** Whether to reconnect after transient failures. Defaults to false. Uses fetch for resumable requests */
    autoReconnect?: boolean;
    /** Maximum consecutive reconnect attempts. Omit for unlimited attempts */
    reconnectRetries?: number;
    /** Initial reconnect delay in milliseconds. Defaults to 1000; a server retry field overrides it */
    reconnectDelay?: number;
    /** Maximum exponential reconnect delay in milliseconds. Defaults to 30000 */
    reconnectMaxDelay?: number;
    /** Allow retry or visibility-resume of methods other than GET/HEAD. Defaults to false; requires server-side idempotency */
    retryUnsafeMethods?: boolean;
    /** HTTP method to use (GET, POST, etc.). Defaults to GET */
    method?: string;
    /** Open a new subscription (clears text and cursor), or close it. Resets to null after execution */
    operation?: "open" | "close" | null;
    /** Keep the connection open while hidden. Defaults to true; false resumes visibility-paused subscriptions when replay is allowed */
    openWhenHidden?: boolean;
    /** Current connection status */
    status?: EventSourceStatus;
    /** Latest received payload as text */
    data?: string | null;
    /** Accumulated text for this subscription, preserved during reconnects and visibility pauses */
    streamData?: string | null;
    /** Minimum milliseconds between streamData updates. Defaults to 50 */
    streamDataThrottle?: number;
    /** Accumulate and publish streamData. Defaults to true */
    streamDataEnabled?: boolean;
    /** Maximum retained streamData length in UTF-16 units, keeping the newest text. Defaults to 1048576; 0 is unlimited. */
    streamDataMaxLength?: number;
    /** Batch message updates over this many milliseconds. Defaults to 0 (publish every event) */
    messageThrottle?: number;
    /** Maximum events per published batch. Defaults to 100; a full batch is flushed immediately */
    messageBatchSize?: number;
    /** Maximum buffered SSE event characters. Defaults to 1048576; oversized events terminate the connection */
    maxEventSize?: number;
    /** Latest received message */
    message?: EventSourceMessage | null;
    /** Ordered events in the latest batch, published only when messageThrottle is greater than 0 */
    messages?: EventSourceMessage[];
    /** Last SSE cursor, including inherited and empty IDs. Fetch resumes with Last-Event-ID; server replay is required */
    lastEventId?: string | null;
    /** Latest received event name */
    event?: string | null;
    /** Error information */
    errorEvent?: EventSourceErrorEvent | null;
}
