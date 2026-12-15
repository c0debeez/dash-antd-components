import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoVolumeSliderProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoVolumeSlider = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoVolumeSlider,
    }))
);

/** Volume Slider for the nearest Video player. */
const VideoVolumeSlider = (props: VideoVolumeSliderProps) => (
    <AsyncBoundary
        componentName="VideoVolumeSlider"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoVolumeSlider {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoVolumeSlider;
