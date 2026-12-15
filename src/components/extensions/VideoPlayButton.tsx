import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoPlayButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoPlayButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoPlayButton,
    }))
);

/** Play Button for the nearest Video player. */
const VideoPlayButton = (props: VideoPlayButtonProps) => (
    <AsyncBoundary
        componentName="VideoPlayButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoPlayButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoPlayButton;
