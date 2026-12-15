import React from "react";
import { getLoadingState } from "utils/dash3";
import type { AudioPlaylistProps } from "props/extensions/Audio";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioPlaylist = React.lazy(() =>
    import(/* webpackChunkName: "async-audio" */ "../fragments/Audio").then((module) => ({
        default: module.AudioPlaylist,
    }))
);

/** playlist for the nearest Audio player. */
const AudioPlaylist = (props: AudioPlaylistProps) => (
    <AsyncBoundary
        componentName="AudioPlaylist"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioPlaylist {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default AudioPlaylist;
