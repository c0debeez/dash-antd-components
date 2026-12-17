import React from "react";
import { CountUpProps } from "props/extensions/Count";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const CountUpRuntime = React.lazy(() => import(/* webpackChunkName: "async-count" */ "../fragments/CountUp"));

/** Animated number powered by react-countup. */
const CountUp = (props: CountUpProps) => (
    <AsyncBoundary
        componentName="CountUp"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <CountUpRuntime {...props} />
    </AsyncBoundary>
);

export default CountUp;
