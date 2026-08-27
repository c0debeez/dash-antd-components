import React from "react";
import { TimelineProps } from "props/dataDisplay/Timeline";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTimeline = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Timeline")
);

/** Timeline */
const Timeline = (props: TimelineProps) => (
    <AsyncBoundary
        componentName="Timeline"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTimeline {...props} />
    </AsyncBoundary>
);

export default Timeline;
