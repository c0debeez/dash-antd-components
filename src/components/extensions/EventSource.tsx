import React from "react";
import { EventSourceProps } from "props/extensions/EventSource";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyEventSource = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../fragments/EventSource"));

/** EventSource */
const EventSource = (props: EventSourceProps) => (
    <AsyncBoundary
        componentName="EventSource"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyEventSource {...props} />
    </AsyncBoundary>
);

export default EventSource;
