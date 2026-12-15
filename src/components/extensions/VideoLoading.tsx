import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoLoadingProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoLoading = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoLoading,
    }))
);

/** Loading for the nearest Video player. */
const VideoLoading = (props: VideoLoadingProps) => (
    <AsyncBoundary
        componentName="VideoLoading"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoLoading {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoLoading;
