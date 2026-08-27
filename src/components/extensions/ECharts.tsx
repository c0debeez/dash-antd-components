import React from "react";
import { EChartsProps } from "props/echarts";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyECharts = React.lazy(
    () => import(/* webpackChunkName: "async-echarts" */ "../fragments/async/extensions/ECharts")
);

/** Declarative Apache ECharts visualization with Dash-compatible interaction properties. */
const ECharts = (props: EChartsProps) => (
    <AsyncBoundary
        componentName="ECharts"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyECharts {...props} />
    </AsyncBoundary>
);

export default ECharts;
