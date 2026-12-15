import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoCaptionsButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoCaptionsButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoCaptionsButton,
    }))
);

/** Captions Button for the nearest Video player. */
const VideoCaptionsButton = (props: VideoCaptionsButtonProps) => (
    <AsyncBoundary
        componentName="VideoCaptionsButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoCaptionsButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoCaptionsButton;
