import React from "react";
import { StatisticTimerProps } from "props/dataDisplay/StatisticTimer";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyStatisticTimer = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/StatisticTimer")
);

/** Count-up or countdown statistic timer. */
const StatisticTimer = (props: StatisticTimerProps) => (
    <AsyncBoundary
        componentName="StatisticTimer"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyStatisticTimer {...props} />
    </AsyncBoundary>
);

export default StatisticTimer;
