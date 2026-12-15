import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioSkipButtonProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioSkipButton = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioSkipButton,
    }))
);

/** skip button for the nearest Audio player. */
const AudioSkipButton = (props: AudioSkipButtonProps) => (
    <AsyncBoundary
        componentName="AudioSkipButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioSkipButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioSkipButton;
