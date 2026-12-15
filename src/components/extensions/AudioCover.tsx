import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioCoverProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioCover = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioCover,
    }))
);

/** cover for the nearest Audio player. */
const AudioCover = (props: AudioCoverProps) => (
    <AsyncBoundary
        componentName="AudioCover"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioCover {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioCover;
