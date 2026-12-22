import React, { useCallback, useEffect, useMemo, useRef } from "react";
import { io, Socket } from "socket.io-client";
import type { SocketIOError, SocketIOProps, SocketIOStatus } from "props/extensions/SocketIO";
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
    const messageSequenceRef = useRef(0);
    const setPropsRef = useRef(setProps);
    const namespace = namespaceProp ?? "/";
    const autoConnect = connectProp ?? true;
    const eventsRef = useRef(events);
    eventsRef.current = events;
    const ackSequence = useRef(0);
    const connectionGeneration = useRef(0);
    const authKey = useMemo(() => JSON.stringify(auth ?? {}), [auth]);
    const optionsKey = useMemo(() => JSON.stringify(options ?? {}), [options]);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    const updateStatus = useCallback((status: SocketIOStatus) => {
        setPropsRef.current?.({ status });
    }, []);

    useEffect(() => {
        const socket = io(connectionEndpoint(url, namespace), {
            ...(JSON.parse(optionsKey) as Record<string, unknown>),
            auth: JSON.parse(authKey) as Record<string, unknown>,
            autoConnect,
        });
        socketRef.current = socket;

        setPropsRef.current?.({ status: autoConnect ? "CONNECTING" : "DISCONNECTED", socketId: null });

        const handleConnect = () => {
            setPropsRef.current?.({ status: "CONNECTED", socketId: socket.id ?? null });
        };
        const handleDisconnect = () => {
            connectionGeneration.current++;
            setPropsRef.current?.({ status: "DISCONNECTED", socketId: null });
        };
        const handleConnectError = (error: Error) => {
            setPropsRef.current?.({
                status: "DISCONNECTED",
                socketId: null,
                error: serializeError(error, "connect_error"),
            });
        };
        const handleReconnectAttempt = () => updateStatus("CONNECTING");
        const handleMessage = (event: string, ...args: unknown[]) => {
            const listenedEvents = eventsRef.current;
            if (listenedEvents?.length && !listenedEvents.includes(event)) return;
            // Socket.IO appends the server's acknowledgement callback after the payload.
            if (typeof args[args.length - 1] === "function") args.pop();
            setPropsRef.current?.({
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
    }, [authKey, autoConnect, namespace, optionsKey, updateStatus, url]);

    // A Dash layout refresh can replace the props without remounting the connected socket.
    useEffect(() => {
        const socket = socketRef.current;
        if (socket?.connected && (socketId !== socket.id || status !== "CONNECTED")) {
            setPropsRef.current?.({ status: "CONNECTED", socketId: socket.id ?? null });
        }
    }, [socketId, status]);

    useEffect(() => {
        if (!operation || !socketRef.current) return;
        if (operation === "connect") {
            if (!socketRef.current.connected) {
                updateStatus("CONNECTING");
                socketRef.current.connect();
            }
        } else {
            socketRef.current.disconnect();
            updateStatus("DISCONNECTED");
        }
        setPropsRef.current?.({ operation: null });
    }, [operation, updateStatus]);

    useEffect(() => {
        const socket = socketRef.current;
        if (!emitCommand || !socket) return;

        // Consume the command immediately. A delayed ACK must not clear a later emit.
        setPropsRef.current?.({ emit: null });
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
                    setPropsRef.current?.({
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
                if (current())
                    setPropsRef.current?.({ error: { ...serializeError(error, emitCommand.event), ...correlation } });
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
