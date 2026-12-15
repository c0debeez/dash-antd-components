import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoTimelineProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoTimeline = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoTimeline,
    }))
);

/** Timeline for the nearest Video player. */
const VideoTimeline = (props: VideoTimelineProps) => (
    <AsyncBoundary
        componentName="VideoTimeline"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoTimeline {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoTimeline;
