import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioTrackButtonProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioTrackButton = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioTrackButton,
    }))
);

/** track button for the nearest Audio player. */
const AudioTrackButton = (props: AudioTrackButtonProps) => (
    <AsyncBoundary
        componentName="AudioTrackButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioTrackButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioTrackButton;
