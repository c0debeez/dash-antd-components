import { DashBaseProps } from "props/dash";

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
    /** List of event names to listen to */
    events?: string[];
    /** Additional headers to send with the request */
    headers?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * Body to send with fetch-based SSE requests. Objects and lists are JSON encoded automatically.
     */
    body?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether to send credentials (cookies, authorization headers) with the request */
    withCredentials?: boolean;
    /** Whether to connect immediately on component mount */
    immediate?: boolean;
    /** Whether to reconnect automatically when the connection is disconnected */
    autoReconnect?: boolean;
    /** Maximum number of reconnect attempts */
    reconnectRetries?: number;
    /** Delay in milliseconds before reconnecting */
    reconnectDelay?: number;
    /** HTTP method to use (GET, POST, etc.) */
    method?: string;
    /** Operation to perform on the EventSource connection */
    operation?: "open" | "close" | null;
    /** Whether to keep the connection open when the page is hidden */
    openWhenHidden?: boolean;
    /** Current connection status */
    status?: EventSourceStatus;
    /** Latest received payload as text */
    data?: string | null;
    /** Complete text accumulated from received events in the current connection */
    streamData?: string | null;
    /** Minimum milliseconds between streamData updates. Defaults to 50 */
    streamDataThrottle?: number;
    /** Latest received message */
    message?: EventSourceMessage | null;
    /** Last server-sent event ID */
    lastEventId?: string | null;
    /** Latest received event name */
    event?: string | null;
    /** Error information */
    errorEvent?: EventSourceErrorEvent | null;
    /** Number of messages received */
    n_messages?: number;
    /** Number of connection errors observed */
    n_errors?: number;
    /** Number of times the connection entered CONNECTED status */
    n_opens?: number;
    /** Number of times the connection entered DISCONNECTED status */
    n_closes?: number;
}
