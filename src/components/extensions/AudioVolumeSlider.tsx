import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioVolumeSliderProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioVolumeSlider = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioVolumeSlider,
    }))
);

/** volume slider for the nearest Audio player. */
const AudioVolumeSlider = (props: AudioVolumeSliderProps) => (
    <AsyncBoundary
        componentName="AudioVolumeSlider"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioVolumeSlider {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioVolumeSlider;
