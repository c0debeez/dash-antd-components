import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoPosterProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoPoster = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoPoster,
    }))
);

/** Poster for the nearest Video player. */
const VideoPoster = (props: VideoPosterProps) => (
    <AsyncBoundary
        componentName="VideoPoster"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoPoster {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoPoster;
