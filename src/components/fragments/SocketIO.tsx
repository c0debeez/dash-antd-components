import React, { useCallback, useEffect, useMemo, useRef } from "react";
import { io, Socket } from "socket.io-client";
import type { SocketIOError, SocketIOProps, SocketIOStatus } from "props/extensions/SocketIO";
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
    namespace = "/",
    events = [],
    auth,
    autoConnect = true,
    options,
    emit: emitCommand,
    operation,
    status: _status,
    socketId: _socketId,
    message: _message,
    acknowledgement: _acknowledgement,
    error: _error,
    loading_state,
    setProps,
    ...others
}: SocketIOProps) => {
    void _status;
    void _socketId;
    void _message;
    void _acknowledgement;
    void _error;

    const socketRef = useRef<Socket | null>(null);
    const messageSequenceRef = useRef(0);
    const setPropsRef = useRef(setProps);
    const eventsKey = useMemo(() => JSON.stringify(events), [events]);
    const authKey = useMemo(() => JSON.stringify(auth ?? {}), [auth]);
    const optionsKey = useMemo(() => JSON.stringify(options ?? {}), [options]);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    const updateStatus = useCallback((status: SocketIOStatus) => {
        setPropsRef.current?.({ status });
    }, []);

    useEffect(() => {
        const listenedEvents = JSON.parse(eventsKey) as string[];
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
            if (listenedEvents.length && !listenedEvents.includes(event)) return;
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
            socket.disconnect();
            socketRef.current = null;
        };
    }, [authKey, autoConnect, eventsKey, namespace, optionsKey, updateStatus, url]);

    useEffect(() => {
        if (!operation || !socketRef.current) return;
        if (operation === "connect") {
            updateStatus("CONNECTING");
            socketRef.current.connect();
        } else {
            socketRef.current.disconnect();
            updateStatus("DISCONNECTED");
        }
        setPropsRef.current?.({ operation: null });
    }, [operation, updateStatus]);

    useEffect(() => {
        const socket = socketRef.current;
        if (!emitCommand || !socket) return;

        const send = async () => {
            try {
                if (emitCommand.acknowledgement) {
                    const emitter =
                        typeof emitCommand.timeout === "number" ? socket.timeout(emitCommand.timeout) : socket;
                    const data =
                        typeof emitCommand.data === "undefined"
                            ? await emitter.emitWithAck(emitCommand.event)
                            : await emitter.emitWithAck(emitCommand.event, emitCommand.data);
                    setPropsRef.current?.({
                        acknowledgement: {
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
                setPropsRef.current?.({ error: serializeError(error, emitCommand.event) });
            } finally {
                setPropsRef.current?.({ emit: null });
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
            {...others}
        />
    );
};

export default SocketIOComponent;
