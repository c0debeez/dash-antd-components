import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoOverlayProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoOverlay = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoOverlay,
    }))
);

/** Overlay for the nearest Video player. */
const VideoOverlay = (props: VideoOverlayProps) => (
    <AsyncBoundary
        componentName="VideoOverlay"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoOverlay {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoOverlay;
