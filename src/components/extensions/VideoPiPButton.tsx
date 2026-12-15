import React from "react";
import { getLoadingState } from "utils/dash3";
import type { VideoPiPButtonProps } from "props/extensions/Video";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyVideoPiPButton = React.lazy(() =>
    import(/* webpackChunkName: "async-video" */ "../fragments/Video").then((module) => ({
        default: module.VideoPiPButton,
    }))
);

/** Pi PButton for the nearest Video player. */
const VideoPiPButton = (props: VideoPiPButtonProps) => (
    <AsyncBoundary
        componentName="VideoPiPButton"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyVideoPiPButton {...props} data-dash-is-loading={getLoadingState(props.loading_state) || undefined} />
    </AsyncBoundary>
);
export default VideoPiPButton;
