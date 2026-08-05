import React from "react";
import { CountUpProps } from "props/count";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyCountUp = React.lazy(
    () => import(/* webpackChunkName: "async-count" */ "../fragments/async/extensions/CountUp")
);

/** Animated number powered by react-countup. */
const CountUp = (props: CountUpProps) => (
    <AsyncBoundary
        componentName="CountUp"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCountUp {...props} />
    </AsyncBoundary>
);

export default CountUp;
