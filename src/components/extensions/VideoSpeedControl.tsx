import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoSpeedControlProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoSpeedControl = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoSpeedControl,
    }))
);

/** Speed Control for the nearest Video player. */
const VideoSpeedControl = (props: VideoSpeedControlProps) => (
    <AsyncBoundary
        componentName="VideoSpeedControl"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoSpeedControl {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoSpeedControl;
