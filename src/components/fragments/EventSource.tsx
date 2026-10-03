import React, { useCallback, useEffect, useMemo, useRef } from "react";
import type { EventSourceProps } from "props/extensions/EventSource";
import { getLoadingState } from "utils/dash3";

const serializeError = (error: Error | Event): EventSourceProps["errorEvent"] => {
    const maybeError = error as Error;
    const maybeEvent = error as Event;

    return {
        name: maybeError.name,
        message: maybeError.message,
        type: maybeEvent.type,
        timestamp: Date.now(),
    };
};

const parseEventStreamBlock = (block: string) => {
    const message = {
        id: null as string | null,
        event: "message",
        data: [] as string[],
    };

    block.split("\n").forEach((line) => {
        if (!line || line.startsWith(":")) {
            return;
        }

        const separatorIndex = line.indexOf(":");
        const field = separatorIndex === -1 ? line : line.slice(0, separatorIndex);
        const value = separatorIndex === -1 ? "" : line.slice(separatorIndex + 1).replace(/^ /, "");

        if (field === "id") {
            message.id = value;
        } else if (field === "event") {
            message.event = value || "message";
        } else if (field === "data") {
            message.data.push(value);
        }
    });

    return {
        id: message.id,
        event: message.event,
        data: message.data.join("\n"),
    };
};

/** EventSource */
const EventSource = ({
    id,
    className,
    style,
    tabIndex,
    url,
    events = [],
    headers,
    body,
    withCredentials,
    immediate = true,
    autoReconnect = false,
    reconnectRetries,
    reconnectDelay,
    method = "GET",
    operation,
    openWhenHidden,
    status: _status,
    data: _data,
    streamData: _streamData,
    streamDataThrottle = 50,
    message: _message,
    lastEventId: _lastEventId,
    event: _event,
    errorEvent: _errorEvent,
    loading_state,
    setProps,
    ...others
}: EventSourceProps) => {
    void _data;
    void _message;
    void _lastEventId;
    void _event;
    void _errorEvent;

    const normalizedMethod = (method || "GET").toUpperCase();
    const shouldUseFetch = normalizedMethod !== "GET" || !!body || !!headers || typeof withCredentials !== "undefined";
    const eventNamesKey = useMemo(() => events.join("\u0000"), [events]);
    const eventNames = useMemo(() => (eventNamesKey ? eventNamesKey.split("\u0000") : []), [eventNamesKey]);

    const headersKey = useMemo(() => JSON.stringify(headers ?? {}), [headers]);
    const requestHeaders = useMemo(() => JSON.parse(headersKey) as Record<string, string>, [headersKey]);
    const requestBody = useMemo(() => {
        if (body === null || typeof body === "undefined") {
            return undefined;
        }
        return typeof body === "string" ? body : JSON.stringify(body);
    }, [body]);
    const hasJsonBody = body !== null && typeof body === "object";
    const hasContentTypeHeader = useMemo(
        () => Object.keys(requestHeaders).some((header) => header.toLowerCase() === "content-type"),
        [requestHeaders]
    );

    const eventSourceRef = useRef<globalThis.EventSource | null>(null);
    const abortControllerRef = useRef<AbortController | null>(null);
    const reconnectTimerRef = useRef<number | null>(null);
    const explicitlyClosedRef = useRef(false);
    const retryRef = useRef(0);
    const openConnectionRef = useRef<(resetRetries?: boolean) => void>(() => {});
    const setPropsRef = useRef(setProps);
    const streamDataRef = useRef(_streamData || "");
    const streamDataThrottleRef = useRef(streamDataThrottle);
    const streamDataTimerRef = useRef<number | null>(null);
    const statusRef = useRef<EventSourceProps["status"]>(_status);
    const mountedRef = useRef(true);
    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    const emitProps = useCallback((updates: Record<string, unknown>) => {
        if (mountedRef.current) {
            setPropsRef.current?.(updates);
        }
    }, []);

    const clearStreamDataTimer = useCallback(() => {
        if (streamDataTimerRef.current !== null) {
            window.clearTimeout(streamDataTimerRef.current);
            streamDataTimerRef.current = null;
        }
    }, []);

    useEffect(() => {
        streamDataThrottleRef.current = Math.max(streamDataThrottle, 0);
    }, [streamDataThrottle]);

    useEffect(
        () => () => {
            mountedRef.current = false;
            clearStreamDataTimer();
        },
        [clearStreamDataTimer]
    );

    const clearReconnectTimer = useCallback(() => {
        if (reconnectTimerRef.current === null) {
            return;
        }
        window.clearTimeout(reconnectTimerRef.current);
        reconnectTimerRef.current = null;
    }, []);

    const emitStatus = useCallback(
        (nextStatus: EventSourceProps["status"]) => {
            if (!nextStatus || statusRef.current === nextStatus) {
                return;
            }

            const updates: Record<string, unknown> = { status: nextStatus };

            statusRef.current = nextStatus;
            emitProps(updates);
        },
        [emitProps]
    );

    const publishStreamData = useCallback(
        (force = false) => {
            const publish = () => {
                streamDataTimerRef.current = null;
                emitProps({ streamData: streamDataRef.current });
            };

            if (force) {
                clearStreamDataTimer();
                publish();
                return;
            }

            if (streamDataTimerRef.current !== null) {
                return;
            }

            const throttle = streamDataThrottleRef.current;
            if (throttle === 0) {
                publish();
                return;
            }

            streamDataTimerRef.current = window.setTimeout(publish, throttle);
        },
        [clearStreamDataTimer, emitProps]
    );

    const resetStreamData = useCallback(() => {
        clearStreamDataTimer();
        streamDataRef.current = "";
        emitProps({ streamData: "" });
    }, [clearStreamDataTimer, emitProps]);

    const emitMessage = useCallback(
        (data: string | null, eventName: string | null, lastEventId: string | null) => {
            if (data === null || typeof data === "undefined") {
                return;
            }

            streamDataRef.current += data;
            publishStreamData();
            const message = {
                id: lastEventId,
                event: eventName || "message",
                data,
                timestamp: Date.now(),
            };

            emitProps({
                data,
                message,
                event: message.event,
                lastEventId,
            });
        },
        [emitProps, publishStreamData]
    );

    const emitError = useCallback(
        (error: Error | Event) => {
            emitProps({
                errorEvent: serializeError(error),
            });
        },
        [emitProps]
    );

    const closeConnection = useCallback(
        (explicit = true, emitDisconnected = true, flushStreamData = true) => {
            explicitlyClosedRef.current = explicit;
            clearReconnectTimer();
            if (flushStreamData) {
                publishStreamData(true);
            } else {
                clearStreamDataTimer();
            }
            eventSourceRef.current?.close();
            eventSourceRef.current = null;
            abortControllerRef.current?.abort();
            abortControllerRef.current = null;
            if (emitDisconnected) {
                emitStatus("DISCONNECTED");
            }
        },
        [clearReconnectTimer, clearStreamDataTimer, emitStatus, publishStreamData]
    );

    const scheduleReconnect = useCallback(() => {
        if (!autoReconnect || explicitlyClosedRef.current) {
            return;
        }

        if (typeof reconnectRetries === "number" && retryRef.current >= reconnectRetries) {
            return;
        }

        retryRef.current += 1;
        reconnectTimerRef.current = window.setTimeout(
            () => openConnectionRef.current(false),
            typeof reconnectDelay === "number" ? reconnectDelay : 1000
        );
    }, [autoReconnect, reconnectDelay, reconnectRetries]);

    const handleDisconnect = useCallback(
        (error?: Error | Event) => {
            if (error) {
                emitError(error);
            }
            emitStatus("DISCONNECTED");
            closeConnection(false, false);
            scheduleReconnect();
        },
        [closeConnection, emitError, emitStatus, scheduleReconnect]
    );

    const openConnection = useCallback(
        (resetRetries = true) => {
            closeConnection(false, false);
            explicitlyClosedRef.current = false;
            if (resetRetries) {
                retryRef.current = 0;
            }

            resetStreamData();
            emitStatus("CONNECTING");

            if (!shouldUseFetch) {
                const source = new globalThis.EventSource(url, { withCredentials });
                eventSourceRef.current = source;

                source.onopen = () => emitStatus("CONNECTED");
                source.onmessage = (event) => {
                    emitStatus("CONNECTED");
                    emitMessage(event.data ?? null, "message", event.lastEventId || null);
                };
                source.onerror = (event) => handleDisconnect(event);

                eventNames.forEach((eventName) => {
                    source.addEventListener(eventName, (event) => {
                        const messageEvent = event as MessageEvent<string>;
                        emitStatus("CONNECTED");
                        emitMessage(messageEvent.data ?? null, eventName, messageEvent.lastEventId || null);
                    });
                });

                return;
            }

            const controller = new AbortController();
            abortControllerRef.current = controller;

            const readStream = async () => {
                try {
                    const response = await fetch(url, {
                        method: normalizedMethod,
                        headers: {
                            Accept: "text/event-stream",
                            "Cache-Control": "no-cache",
                            ...(hasJsonBody && !hasContentTypeHeader ? { "Content-Type": "application/json" } : {}),
                            ...requestHeaders,
                        },
                        body: normalizedMethod === "GET" ? undefined : requestBody,
                        credentials: withCredentials ? "include" : "same-origin",
                        signal: controller.signal,
                    });

                    if (!response.ok) {
                        throw new Error(`Failed to connect: ${response.status} ${response.statusText}`);
                    }
                    if (!response.body) {
                        throw new Error("ReadableStream is not available on the EventSource response.");
                    }

                    emitStatus("CONNECTED");

                    const reader = response.body.getReader();
                    const decoder = new TextDecoder();
                    let streamBuffer = "";

                    while (!explicitlyClosedRef.current) {
                        const { done, value } = await reader.read();
                        if (done) {
                            break;
                        }

                        streamBuffer += decoder.decode(value, { stream: true });
                        streamBuffer = streamBuffer.replace(/\r\n/g, "\n").replace(/\r/g, "\n");

                        let blockEndIndex = streamBuffer.indexOf("\n\n");
                        while (blockEndIndex !== -1) {
                            const block = streamBuffer.slice(0, blockEndIndex);
                            streamBuffer = streamBuffer.slice(blockEndIndex + 2);
                            const parsed = parseEventStreamBlock(block);
                            if (parsed.data) {
                                emitMessage(parsed.data, parsed.event, parsed.id);
                            }
                            blockEndIndex = streamBuffer.indexOf("\n\n");
                        }
                    }

                    if (!explicitlyClosedRef.current) {
                        handleDisconnect();
                    }
                } catch (error) {
                    if (!explicitlyClosedRef.current) {
                        handleDisconnect(error as Error);
                    }
                }
            };

            void readStream();
        },
        [
            closeConnection,
            emitMessage,
            emitStatus,
            eventNames,
            handleDisconnect,
            normalizedMethod,
            hasContentTypeHeader,
            hasJsonBody,
            requestBody,
            requestHeaders,
            resetStreamData,
            shouldUseFetch,
            url,
            withCredentials,
        ]
    );

    useEffect(() => {
        openConnectionRef.current = openConnection;
    }, [openConnection]);

    useEffect(() => {
        if (immediate) {
            openConnection();
        }
        return () => closeConnection(true, false, false);
    }, [closeConnection, immediate, openConnection]);

    useEffect(() => {
        if (openWhenHidden !== false) {
            return undefined;
        }

        const handleVisibilityChange = () => {
            if (document.visibilityState === "hidden") {
                closeConnection(true);
            }
        };

        document.addEventListener("visibilitychange", handleVisibilityChange);
        return () => document.removeEventListener("visibilitychange", handleVisibilityChange);
    }, [closeConnection, openWhenHidden]);

    useEffect(() => {
        if (!operation) {
            return;
        }
        if (operation === "close") {
            closeConnection(true);
        } else if (operation === "open") {
            openConnection();
        }
        emitProps({ operation: null });
    }, [closeConnection, emitProps, openConnection, operation]);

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

export default EventSource;
