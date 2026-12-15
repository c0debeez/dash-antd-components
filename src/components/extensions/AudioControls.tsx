import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioControlsProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioControls = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioControls,
    }))
);

/** controls for the nearest Audio player. */
const AudioControls = (props: AudioControlsProps) => (
    <AsyncBoundary
        componentName="AudioControls"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioControls {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioControls;
