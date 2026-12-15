import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioWaveformProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioWaveform = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio")
        .then((m) => m.loadVisualizer())
        .then((module) => ({
            default: module.AudioWaveform,
        }))
);

/** waveform for the nearest Audio player. */
const AudioWaveform = (props: AudioWaveformProps) => (
    <AsyncBoundary
        componentName="AudioWaveform"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioWaveform {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioWaveform;
