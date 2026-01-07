import React, { useEffect, useMemo } from "react";
import { useEventSource, useFetchEventSource } from "@reactuses/core";
import { AutoReconnectOption, EventSourceProps, UseEventSourceAutoReconnectOptions } from "../../props/eventsource";


const normalizeAutoReconnect = (
    option?: AutoReconnectOption
): UseEventSourceAutoReconnectOptions => {
    if (!option) {
        return undefined;
    }
    if (option === true) {
        return {};
    }
    return option;
};

/** EventSource */
const EventSource = ({
    url,
    events = [],
    headers,
    body,
    withCredentials,
    immediate = true,
    autoReconnect = false,
    method = "GET",
    operation,
    openWhenHidden,
    setProps
}: EventSourceProps) => {
    const normalizedMethod = (method || "GET").toUpperCase();
    const shouldUseFetch =
        normalizedMethod !== "GET" ||
        !!body ||
        !!headers ||
        typeof withCredentials !== "undefined";
    const normalizedAutoReconnect = useMemo(
        () => normalizeAutoReconnect(autoReconnect),
        [autoReconnect]
    );
    const resolvedAutoReconnect = typeof autoReconnect === "undefined" ? false : autoReconnect;
    const eventSourceResult = useEventSource(url, events, {
        immediate: !shouldUseFetch && immediate,
        autoReconnect: !shouldUseFetch ? normalizedAutoReconnect : undefined
    });
    const fetchEventSourceResult = useFetchEventSource(url, {
    immediate: shouldUseFetch ? immediate : false,
    autoReconnect: shouldUseFetch ? normalizedAutoReconnect : undefined,
    headers,
    body,
    withCredentials,
    method: normalizedMethod,
    openWhenHidden: openWhenHidden ?? true,
});

    const {
        status: nativeStatus,
        data: nativeData,
        event: nativeEvent,
        close: nativeClose,
        open: nativeOpen,
        error: nativeError
    } = eventSourceResult;

    const {
        status: fetchStatus,
        data: fetchData,
        event: fetchEvent,
        close: fetchClose,
        open: fetchOpen,
        error: fetchError
    } = fetchEventSourceResult;

    const status = shouldUseFetch ? fetchStatus : nativeStatus;
    const data = shouldUseFetch ? fetchData : nativeData;
    const eventName = shouldUseFetch ? fetchEvent : nativeEvent;
    const error = shouldUseFetch ? fetchError : nativeError;
    const close = shouldUseFetch ? fetchClose : nativeClose;
    const open = shouldUseFetch ? fetchOpen : nativeOpen;

    useEffect(() => {
        if (shouldUseFetch) {
            nativeClose();
        } else {
            fetchClose();
        }
    }, [shouldUseFetch, nativeClose, fetchClose]);

    useEffect(() => {
        if (typeof status === "undefined") {
            return;
        }
        setProps?.({ status });
    }, [status, setProps]);

    useEffect(() => {
        if (!resolvedAutoReconnect && status === "DISCONNECTED" && data) {
            close();
        }
    }, [resolvedAutoReconnect, status, data, close]);

    useEffect(() => {
        setProps?.({ data });
    }, [data, setProps]);

    useEffect(() => {
        if (!eventName) {
            return;
        }
        setProps?.({ event: eventName });
    }, [eventName, setProps]);

    useEffect(() => {
        if (!operation) {
            return;
        }
        if (operation === "close") {
            close();
        } else if (operation === "open") {
            open();
        }
        setProps?.({ operation: null });
    }, [operation, close, open, setProps]);

    useEffect(() => {
        if (!error) {
            return;
        }
        setProps?.({
            errorEvent: {
                timestamp: Date.now()
            }
        });
    }, [error, setProps]);

    return <></>;
};

export default EventSource;
