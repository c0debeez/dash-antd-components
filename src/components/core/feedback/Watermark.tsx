import React from "react";
import { WatermarkProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyWatermark = React.lazy(() => import(/* webpackChunkName: "async-media" */ "../../fragments/Watermark"));

/** Watermark */
const Watermark = (props: WatermarkProps) => (
    <AsyncBoundary
        componentName="Watermark"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyWatermark {...props} />
    </AsyncBoundary>
);

export default Watermark;
