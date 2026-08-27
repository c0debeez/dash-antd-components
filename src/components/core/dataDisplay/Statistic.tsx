import React from "react";
import { StatisticProps } from "props/dataDisplay/Statistic";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyStatistic = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Statistic")
);

/** Statistic */
const Statistic = (props: StatisticProps) => (
    <AsyncBoundary
        componentName="Statistic"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyStatistic {...props} />
    </AsyncBoundary>
);

export default Statistic;
