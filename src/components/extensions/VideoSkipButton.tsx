import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoSkipButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoSkipButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoSkipButton,
    }))
);

/** Skip Button for the nearest Video player. */
const VideoSkipButton = (props: VideoSkipButtonProps) => (
    <AsyncBoundary
        componentName="VideoSkipButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoSkipButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoSkipButton;
