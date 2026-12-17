import React from "react";
import { CountDownProps } from "props/extensions/Count";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const CountDownRuntime = React.lazy(() => import(/* webpackChunkName: "async-count" */ "../fragments/CountDown"));

/** Countdown timer powered by react-countdown. */
const CountDown = (props: CountDownProps) => (
    <AsyncBoundary
        componentName="CountDown"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <CountDownRuntime {...props} />
    </AsyncBoundary>
);

export default CountDown;
