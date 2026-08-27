import React from "react";
import { ListyProps } from "props/dataDisplay/Listy";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyListy = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Listy")
);

/** Listy */
const Listy = (props: ListyProps) => (
    <AsyncBoundary
        componentName="Listy"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyListy {...props} />
    </AsyncBoundary>
);

export default Listy;
