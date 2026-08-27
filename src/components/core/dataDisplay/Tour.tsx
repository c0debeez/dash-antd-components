import React from "react";
import { TourProps } from "props/dataDisplay/Tour";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTour = React.lazy(
    () => import(/* webpackChunkName: "async-overlay" */ "../../fragments/async/dataDisplay/Tour")
);

/** Tour */
const Tour = (props: TourProps) => (
    <AsyncBoundary
        componentName="Tour"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTour {...props} />
    </AsyncBoundary>
);

export default Tour;
