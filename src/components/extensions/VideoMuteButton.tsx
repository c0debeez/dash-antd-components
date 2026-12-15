import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoMuteButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoMuteButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoMuteButton,
    }))
);

/** Mute Button for the nearest Video player. */
const VideoMuteButton = (props: VideoMuteButtonProps) => (
    <AsyncBoundary
        componentName="VideoMuteButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoMuteButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoMuteButton;
