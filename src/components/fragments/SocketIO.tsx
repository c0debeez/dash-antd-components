import React, { useEffect, useEffectEvent, useMemo, useRef } from "react";
import { io, Socket } from "socket.io-client";
import type { SocketIOError, SocketIOProps } from "props/extensions/SocketIO";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const jsonSafe = (value: unknown): unknown => {
    if (typeof value === "undefined") return null;
    try {
        return JSON.parse(JSON.stringify(value));
    } catch {
        return String(value);
    }
};

const serializeError = (error: unknown, event?: string): SocketIOError => {
    const candidate = error as { name?: unknown; message?: unknown } | null;
    return {
        name: typeof candidate?.name === "string" ? candidate.name : undefined,
        message: typeof candidate?.message === "string" ? candidate.message : String(error),
        event,
        timestamp: Date.now(),
    };
};

const connectionEndpoint = (url: string | undefined, namespace: string): string | undefined => {
    if (!url) return namespace === "/" ? undefined : namespace;
    if (namespace === "/") return url;
    return `${url.replace(/\/$/, "")}/${namespace.replace(/^\//, "")}`;
};

/** Socket.IO */
const SocketIOComponent = ({
    id,
    className,
    style,
    tabIndex,
    url,
    namespace: namespaceProp,
    events,
    auth,
    autoConnect: connectProp,
    options,
    emit: emitCommand,
    operation,
    status,
    socketId,
    message: _message,
    acknowledgement: _acknowledgement,
    error: _error,
    loading_state,
    setProps,
    ...others
}: SocketIOProps) => {
    void _message;
    void _acknowledgement;
    void _error;

    const socketRef = useRef<Socket | null>(null);
    const disconnectRef = useRef<(() => void) | null>(null);
    const messageSequenceRef = useRef(0);
    const publish = useEffectEvent((update: Partial<SocketIOProps>) => setProps?.(update));
    const namespace = namespaceProp ?? "/";
    const autoConnect = connectProp ?? true;
    const acceptsEvent = useEffectEvent((event: string) => !events?.length || events.includes(event));
    const ackSequence = useRef(0);
    const connectionGeneration = useRef(0);
    const authKey = useMemo(() => JSON.stringify(auth ?? {}), [auth]);
    const optionsKey = useMemo(() => JSON.stringify(options ?? {}), [options]);

    useEffect(() => {
        const createSocket = (connect: boolean) => {
            const socket = io(connectionEndpoint(url, namespace), {
                ...(JSON.parse(optionsKey) as Record<string, unknown>),
                auth: JSON.parse(authKey) as Record<string, unknown>,
                autoConnect: connect,
            });
            socketRef.current = socket;

            const handleConnect = () => {
                publish({ status: "CONNECTED", socketId: socket.id ?? null });
            };
            const handleDisconnect = () => {
                connectionGeneration.current++;
                publish({ status: "DISCONNECTED", socketId: null });
            };
            const handleConnectError = (error: Error) => {
                publish({
                    status: "DISCONNECTED",
                    socketId: null,
                    error: serializeError(error, "connect_error"),
                });
            };
            const handleReconnectAttempt = () => {
                if (socket.active) publish({ status: "CONNECTING" });
            };
            const handleMessage = (event: string, ...args: unknown[]) => {
                if (!acceptsEvent(event)) return;
                // Socket.IO appends the server's acknowledgement callback after the payload.
                if (typeof args[args.length - 1] === "function") args.pop();
                publish({
                    message: {
                        event,
                        data: jsonSafe(args.length <= 1 ? args[0] : args),
                        timestamp: Date.now(),
                        sequence: ++messageSequenceRef.current,
                    },
                });
            };

            socket.on("connect", handleConnect);
            socket.on("disconnect", handleDisconnect);
            socket.on("connect_error", handleConnectError);
            socket.io.on("reconnect_attempt", handleReconnectAttempt);
            socket.onAny(handleMessage);

            return () => {
                socket.off("connect", handleConnect);
                socket.off("disconnect", handleDisconnect);
                socket.off("connect_error", handleConnectError);
                socket.io.off("reconnect_attempt", handleReconnectAttempt);
                socket.offAny(handleMessage);
                socketRef.current = null;
                socket.disconnect();
            };
        };

        let dispose = createSocket(autoConnect);
        publish({ status: autoConnect ? "CONNECTING" : "DISCONNECTED", socketId: null });
        disconnectRef.current = () => {
            // disconnect() retains buffered packets even when no disconnect event fires.
            dispose();
            dispose = createSocket(false);
        };
        return () => {
            disconnectRef.current = null;
            dispose();
        };
    }, [authKey, autoConnect, namespace, optionsKey, url]);

    // A Dash layout refresh can replace the props without remounting the connected socket.
    useEffect(() => {
        const socket = socketRef.current;
        if (socket?.connected && (socketId !== socket.id || status !== "CONNECTED")) {
            publish({ status: "CONNECTED", socketId: socket.id ?? null });
        }
    }, [socketId, status]);

    useEffect(() => {
        if (!operation || !socketRef.current) return;
        if (operation === "connect") {
            if (!socketRef.current.connected) {
                publish({ status: "CONNECTING" });
                socketRef.current.connect();
            }
        } else {
            disconnectRef.current?.();
            publish({ status: "DISCONNECTED", socketId: null });
        }
        publish({ operation: null });
    }, [operation]);

    useEffect(() => {
        const socket = socketRef.current;
        if (!emitCommand || !socket) return;

        // Consume the command immediately. A delayed ACK must not clear a later emit.
        publish({ emit: null });
        const generation = connectionGeneration.current;
        const { commandId } = emitCommand;
        const correlation = commandId == null ? {} : { commandId };
        const sequence = emitCommand.acknowledgement && commandId == null ? ++ackSequence.current : undefined;
        const current = () =>
            socketRef.current === socket &&
            generation === connectionGeneration.current &&
            (sequence === undefined || sequence === ackSequence.current);
        const send = async () => {
            try {
                // Keep Socket.IO buffering during automatic reconnect, but never replay
                // commands submitted after an explicit disconnect.
                if (!socket.connected && !socket.active) throw new Error("Socket is disconnected");
                if (emitCommand.acknowledgement) {
                    const emitter = socket.timeout(emitCommand.timeout ?? 10000);
                    const data =
                        typeof emitCommand.data === "undefined"
                            ? await emitter.emitWithAck(emitCommand.event)
                            : await emitter.emitWithAck(emitCommand.event, emitCommand.data);
                    if (!current()) return;
                    publish({
                        acknowledgement: {
                            ...correlation,
                            event: emitCommand.event,
                            data: jsonSafe(data),
                            timestamp: Date.now(),
                        },
                    });
                } else if (typeof emitCommand.data === "undefined") {
                    socket.emit(emitCommand.event);
                } else {
                    socket.emit(emitCommand.event, emitCommand.data);
                }
            } catch (error) {
                if (current()) publish({ error: { ...serializeError(error, emitCommand.event), ...correlation } });
            }
        };

        void send();
    }, [emitCommand]);

    return (
        <span
            id={id}
            className={className}
            style={{ display: "none", ...style }}
            tabIndex={tabIndex}
            aria-hidden="true"
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            {...stripDashMetaProps(others)}
        />
    );
};

export default SocketIOComponent;
