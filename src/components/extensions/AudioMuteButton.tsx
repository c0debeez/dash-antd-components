import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioMuteButtonProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioMuteButton = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioMuteButton,
    }))
);

/** mute button for the nearest Audio player. */
const AudioMuteButton = (props: AudioMuteButtonProps) => (
    <AsyncBoundary
        componentName="AudioMuteButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioMuteButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioMuteButton;
