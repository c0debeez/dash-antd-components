import React from "react";
import { CardGridProps } from "props/dataDisplay/CardGrid";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCardGrid = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/CardGrid")
);

/** Grid cell used inside Card. */
const CardGrid = (props: CardGridProps) => (
    <AsyncBoundary
        componentName="CardGrid"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCardGrid {...props} />
    </AsyncBoundary>
);

export default CardGrid;
