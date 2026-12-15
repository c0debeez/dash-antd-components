import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioPlayButtonProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioPlayButton = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioPlayButton,
    }))
);

/** play button for the nearest Audio player. */
const AudioPlayButton = (props: AudioPlayButtonProps) => (
    <AsyncBoundary
        componentName="AudioPlayButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioPlayButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioPlayButton;
