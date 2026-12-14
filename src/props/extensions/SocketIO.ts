import { DashBaseProps } from "props/shared/dash";

export type SocketIOStatus = "CONNECTING" | "CONNECTED" | "DISCONNECTED";

export interface SocketIOEmitCommand {
    /** Correlate concurrent acknowledgements and errors. Not sent in the event payload. */
    commandId?: string;
    /** Socket.IO event name to emit. */
    event: string;
    /** JSON-serializable event payload. */
    data?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether to wait for a server acknowledgement. Defaults to false. */
    acknowledgement?: boolean;
    /** Acknowledgement timeout in milliseconds. Defaults to 10000. */
    timeout?: number;
}

export interface SocketIOMessage {
    /** Incoming Socket.IO event name. */
    event: string;
    /** JSON-safe event payload. Multiple event arguments are returned as a list. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Browser timestamp in milliseconds. */
    timestamp: number;
    /** Monotonically increasing sequence number for this component instance. */
    sequence: number;
}

export interface SocketIOAcknowledgement {
    /** The commandId supplied by the caller, if any. */
    commandId?: string;
    /** Emitted Socket.IO event name. */
    event: string;
    /** JSON-safe acknowledgement payload returned by the server. */
    data: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface SocketIOError {
    /** The commandId supplied by the caller, if any. */
    commandId?: string;
    /** Error name when available. */
    name?: string;
    /** Error message. */
    message: string;
    /** Socket.IO event or operation that produced the error. */
    event?: string;
    /** Browser timestamp in milliseconds. */
    timestamp: number;
}

export interface SocketIOOptions {
    /** Engine.IO endpoint path. Defaults to /socket.io. */
    path?: string;
    /** JSON-safe query parameters sent during the Socket.IO handshake. */
    query?: Record<string, string | number | boolean>;
    /** Allowed transports in preference order. Use only websocket on Vercel Functions. */
    transports?: Array<"polling" | "websocket" | "webtransport">;
    /** Whether cross-site requests include credentials. Defaults to false. */
    withCredentials?: boolean;
    /** Whether the client automatically reconnects after a transport failure. Defaults to true. */
    reconnection?: boolean;
    /** Maximum automatic reconnection attempts. Defaults to Infinity in Socket.IO. */
    reconnectionAttempts?: number;
    /** Initial reconnection delay in milliseconds. Defaults to 1000. */
    reconnectionDelay?: number;
    /** Maximum reconnection delay in milliseconds. Defaults to 5000. */
    reconnectionDelayMax?: number;
    /** Randomization factor applied to reconnection delays. Defaults to 0.5. */
    randomizationFactor?: number;
    /** Connection timeout in milliseconds. Defaults to 20000. */
    timeout?: number;
}

export interface SocketIOProps extends DashBaseProps {
    /** Socket.IO server URL. Defaults to the current browser origin. */
    url?: string;
    /** Socket.IO namespace. Defaults to /. */
    namespace?: string;
    /** Incoming event names to expose through message. An empty list listens to every application event. */
    events?: string[];
    /** JSON-safe authentication payload sent during the Socket.IO handshake. */
    auth?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether to connect when the component mounts. Defaults to true. */
    autoConnect?: boolean;
    /** Advanced Socket.IO connection and reconnection options. */
    options?: SocketIOOptions;
    /** Emit an event. Set commandId for independent concurrent acknowledgements; untagged requests keep only the latest. */
    emit?: SocketIOEmitCommand | null;
    /** Connection command. The component resets this property to null after processing it. */
    operation?: "connect" | "disconnect" | null;
    /** Current connection status. Read-only. */
    status?: SocketIOStatus;
    /** Current Socket.IO connection identifier. Read-only and reset on disconnect. */
    socketId?: string | null;
    /** Most recently received application event. Read-only. */
    message?: SocketIOMessage | null;
    /** Most recent server acknowledgement requested through emit. Read-only. */
    acknowledgement?: SocketIOAcknowledgement | null;
    /** Most recent connection or acknowledgement error. Read-only. */
    error?: SocketIOError | null;
}
