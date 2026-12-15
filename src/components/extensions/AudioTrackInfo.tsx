import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioTrackInfoProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioTrackInfo = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioTrackInfo,
    }))
);

/** track info for the nearest Audio player. */
const AudioTrackInfo = (props: AudioTrackInfoProps) => (
    <AsyncBoundary
        componentName="AudioTrackInfo"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioTrackInfo {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioTrackInfo;
