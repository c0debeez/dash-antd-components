import React from "react";
import type { AudioPlayerProps } from "props/extensions/AudioPlayer";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyAudioPlayer = React.lazy(
    () => import(/* webpackChunkName: "async-audio-player" */ "../fragments/async/extensions/AudioPlayer")
);

/** Audio playlist player with declarative playback, optional commands and events. */
const AudioPlayer = (props: AudioPlayerProps) => (
    <AsyncBoundary
        componentName="AudioPlayer"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAudioPlayer {...props} />
    </AsyncBoundary>
);

export default AudioPlayer;
