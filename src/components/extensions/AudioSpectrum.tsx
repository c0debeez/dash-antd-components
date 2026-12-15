import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioSpectrumProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioSpectrum = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio")
        .then((m) => m.loadVisualizer())
        .then((module) => ({
            default: module.AudioSpectrum,
        }))
);

/** spectrum for the nearest Audio player. */
const AudioSpectrum = (props: AudioSpectrumProps) => (
    <AsyncBoundary
        componentName="AudioSpectrum"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioSpectrum {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioSpectrum;
