import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoFullscreenButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoFullscreenButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoFullscreenButton,
    }))
);

/** Fullscreen Button for the nearest Video player. */
const VideoFullscreenButton = (props: VideoFullscreenButtonProps) => (
    <AsyncBoundary
        componentName="VideoFullscreenButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoFullscreenButton
            {...props}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
        />
    </AsyncBoundary>
);
export default VideoFullscreenButton;
