import React from "react";
import { CountDownProps } from "props/count";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyCountDown = React.lazy(
    () => import(/* webpackChunkName: "async-count" */ "../fragments/async/extensions/CountDown")
);

/** Countdown timer powered by react-countdown. */
const CountDown = (props: CountDownProps) => (
    <AsyncBoundary
        componentName="CountDown"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCountDown {...props} />
    </AsyncBoundary>
);

export default CountDown;
