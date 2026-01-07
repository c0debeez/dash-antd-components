import { DashBaseProps } from "props/dash";
import { useEventSource } from "@reactuses/core";


export type AutoReconnectOption = boolean | { retries?: number; delay?: number; };


export type UseEventSourceAutoReconnectOptions = Parameters<typeof useEventSource>[2]["autoReconnect"];

export interface EventSourceProps extends DashBaseProps {
    /** URL to connect to */
    url: string;
    /** List of event names to listen to */
    events?: string[];
    /** Additional headers to send with the request */
    headers?: Record<string, string>;
    /** Body to send with the request (for non-GET methods) */
    body?: string;
    /** Whether to send credentials (cookies, authorization headers) with the request */
    withCredentials?: boolean;
    /** Whether to connect immediately on component mount */
    immediate?: boolean;
    /** Auto-reconnection settings */
    autoReconnect?: AutoReconnectOption;
    /** HTTP method to use (GET, POST, etc.) */
    method?: string;
    /** Operation to perform on the EventSource connection */
    operation?: "open" | "close" | null;
    /** Whether to keep the connection open when the page is hidden */
    openWhenHidden?: boolean;
    /** Current connection status */
    status?: string;
    /** Latest received data */
    data?: unknown;
    /** Latest received event name */
    event?: string;
    /** Error information */
    errorEvent?: { timestamp: number };
}