import React from "react";
import { RateProps } from "props/dataEntry/Rate";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRate = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Rate")
);

/** Rate */
const Rate = (props: RateProps) => (
    <AsyncBoundary componentName="Rate" group="data-entry" componentProps={props as unknown as Record<string, unknown>}>
        <LazyRate {...props} />
    </AsyncBoundary>
);

export default Rate;
