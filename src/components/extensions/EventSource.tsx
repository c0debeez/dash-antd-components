import React from "react";
import { EventSourceProps } from "props/extensions/EventSource";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const EventSourceRuntime = React.lazy(
    () => import(/* webpackChunkName: "async-event-source" */ "../fragments/EventSource")
);

/** EventSource */
const EventSource = ({
    events = [],
    immediate = true,
    autoReconnect = false,
    reconnectDelay = 1000,
    reconnectMaxDelay = 30000,
    retryUnsafeMethods = false,
    method = "GET",
    openWhenHidden = true,
    streamDataEnabled = true,
    streamDataMaxLength = 1048576,
    streamDataThrottle = 50,
    messageThrottle = 0,
    messageBatchSize = 100,
    maxEventSize = 1048576,
    ...props
}: EventSourceProps) => (
    <AsyncBoundary
        componentName="EventSource"
        group="other"
        fallback={null}
        componentProps={props as unknown as Record<string, unknown>}
    >
        <EventSourceRuntime
            {...props}
            events={events}
            immediate={immediate}
            autoReconnect={autoReconnect}
            reconnectDelay={reconnectDelay}
            reconnectMaxDelay={reconnectMaxDelay}
            retryUnsafeMethods={retryUnsafeMethods}
            method={method}
            openWhenHidden={openWhenHidden}
            streamDataEnabled={streamDataEnabled}
            streamDataMaxLength={streamDataMaxLength}
            streamDataThrottle={streamDataThrottle}
            messageThrottle={messageThrottle}
            messageBatchSize={messageBatchSize}
            maxEventSize={maxEventSize}
        />
    </AsyncBoundary>
);

export default EventSource;
