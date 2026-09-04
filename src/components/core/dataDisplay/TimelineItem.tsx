import React from "react";
import { TimelineItemProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTimelineItem = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/TimelineItem")
);

/** Timeline.Item */
const TimelineItem = (props: TimelineItemProps) => (
    <AsyncBoundary
        componentName="TimelineItem"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTimelineItem {...props} />
    </AsyncBoundary>
);

export default TimelineItem;
