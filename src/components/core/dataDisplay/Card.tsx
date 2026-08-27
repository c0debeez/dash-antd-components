import React from "react";
import { CardProps } from "props/dataDisplay/Card";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCard = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Card")
);

/** Card */
const Card = (props: CardProps) => (
    <AsyncBoundary
        componentName="Card"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCard {...props} />
    </AsyncBoundary>
);

export default Card;
