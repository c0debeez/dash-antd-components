import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoControlsProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoControls = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoControls,
    }))
);

/** Controls for the nearest Video player. */
const VideoControls = (props: VideoControlsProps) => (
    <AsyncBoundary
        componentName="VideoControls"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoControls {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoControls;
