import React from "react";
import { WatermarkProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyWatermark = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Watermark"));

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
