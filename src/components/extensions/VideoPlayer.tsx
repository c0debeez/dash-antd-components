import React from "react";
import type { VideoPlayerProps } from "props/extensions/VideoPlayer";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoPlayer = React.lazy(
    () => import(/* webpackChunkName: "async-video-player" */ "../fragments/async/extensions/VideoPlayer")
);

/** Video player for files, HLS, and DASH with declarative playback, optional commands and events. */
const VideoPlayer = (props: VideoPlayerProps) => (
    <AsyncBoundary
        componentName="VideoPlayer"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoPlayer {...props} />
    </AsyncBoundary>
);

export default VideoPlayer;
