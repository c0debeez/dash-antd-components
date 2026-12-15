import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioSpeedControlProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioSpeedControl = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioSpeedControl,
    }))
);

/** speed control for the nearest Audio player. */
const AudioSpeedControl = (props: AudioSpeedControlProps) => (
    <AsyncBoundary
        componentName="AudioSpeedControl"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioSpeedControl {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioSpeedControl;
