import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioTimeDisplayProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioTimeDisplay = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioTimeDisplay,
    }))
);

/** time display for the nearest Audio player. */
const AudioTimeDisplay = (props: AudioTimeDisplayProps) => (
    <AsyncBoundary
        componentName="AudioTimeDisplay"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioTimeDisplay {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioTimeDisplay;
