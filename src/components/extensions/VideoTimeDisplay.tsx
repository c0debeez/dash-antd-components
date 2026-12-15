import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoTimeDisplayProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoTimeDisplay = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoTimeDisplay,
    }))
);

/** Time Display for the nearest Video player. */
const VideoTimeDisplay = (props: VideoTimeDisplayProps) => (
    <AsyncBoundary
        componentName="VideoTimeDisplay"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoTimeDisplay {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoTimeDisplay;
