import React from "react";
import { ChartProps } from "props/extensions/Chart";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyChart = React.lazy(() => import(/* webpackChunkName: "async-chart" */ "../fragments/async/extensions/Chart"));

/** Declarative G2 visualization with Dash-compatible interaction properties. */
const Chart = (props: ChartProps) => (
    <AsyncBoundary
        componentName="Chart"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyChart {...props} />
    </AsyncBoundary>
);

export default Chart;
