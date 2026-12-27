import React, { useEffect, useEffectEvent, useRef } from "react";
import type { EventSourceProps } from "props/extensions/EventSource";
import { stripDashMetaProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";
import { DEFAULT_STREAM_LIMIT, EventSourceSubscription } from "utils/eventSource";

/** EventSource */
const EventSource = (props: EventSourceProps) => {
    const {
        id,
        className,
        style,
        tabIndex,
        url,
        headers,
        body,
        method = "GET",
        events,
        withCredentials,
        immediate = true,
        autoReconnect = false,
        reconnectRetries,
        reconnectDelay = 1000,
        reconnectMaxDelay = 30000,
        retryUnsafeMethods = false,
        openWhenHidden = true,
        maxEventSize = 1048576,
        operation,
        streamDataEnabled = true,
        streamDataMaxLength = DEFAULT_STREAM_LIMIT,
        streamDataThrottle = 50,
        messageThrottle = 0,
        messageBatchSize = 100,
        status,
        data,
        streamData,
        message,
        messages,
        lastEventId,
        event,
        errorEvent,
        loading_state,
        setProps,
        ...others
    } = props;
    void status;
    void data;
    void streamData;
    void message;
    void messages;
    void lastEventId;
    void event;
    void errorEvent;
    const readProps = useEffectEvent(() => props);
    const publish = useEffectEvent((updates: Partial<EventSourceProps>) => setProps?.(updates));
    const wantsConnection = useRef(immediate);
    const subscription = useRef<EventSourceSubscription | undefined>(undefined);
    const headersKey = JSON.stringify(headers ?? {});
    const bodyKey = JSON.stringify(body ?? null);
    const eventsKey = JSON.stringify(events ?? []);

    useEffect(() => {
        const current = readProps();
        const connection = new EventSourceSubscription(current, (updates) => publish(updates));
        subscription.current = connection;
        const onVisibility = () => connection.visibilityChanged();
        document.addEventListener("visibilitychange", onVisibility);
        if (wantsConnection.current && !current.operation) connection.open();
        else if (!current.operation) connection.close();
        return () => {
            document.removeEventListener("visibilitychange", onVisibility);
            connection.dispose();
        };
    }, [
        url,
        headersKey,
        bodyKey,
        eventsKey,
        method,
        withCredentials,
        autoReconnect,
        reconnectRetries,
        reconnectDelay,
        reconnectMaxDelay,
        retryUnsafeMethods,
        openWhenHidden,
        maxEventSize,
    ]);

    useEffect(() => {
        subscription.current?.updatePublication(readProps());
    }, [streamDataEnabled, streamDataMaxLength, streamDataThrottle, messageThrottle, messageBatchSize]);

    useEffect(() => {
        if (!operation) return;
        wantsConnection.current = operation === "open";
        if (operation === "open") subscription.current?.open();
        else subscription.current?.close();
        publish({ operation: null });
    }, [operation]);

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

export default EventSource;
