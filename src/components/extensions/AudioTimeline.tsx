import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioTimelineProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioTimeline = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioTimeline,
    }))
);

/** timeline for the nearest Audio player. */
const AudioTimeline = (props: AudioTimelineProps) => (
    <AsyncBoundary
        componentName="AudioTimeline"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioTimeline {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioTimeline;
