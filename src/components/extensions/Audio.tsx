import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudio = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({ default: module.Audio }))
);

/** Audio player with a playlist, declarative playback and composable controls. */
const Audio = (props: AudioProps) => (
    <AsyncBoundary
        componentName="Audio"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudio {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default Audio;
