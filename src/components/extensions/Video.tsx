import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideo = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({ default: module.Video }))
);

/** Video player with native and HLS playback, WebVTT subtitles and composable controls. */
const Video = (props: VideoProps) => (
    <AsyncBoundary
        componentName="Video"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideo {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default Video;
