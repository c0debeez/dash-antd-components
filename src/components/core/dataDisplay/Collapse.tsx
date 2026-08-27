import React from "react";
import { CollapseProps } from "props/dataDisplay/Collapse";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCollapse = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/Collapse")
);

/** Collapse */
const Collapse = (props: CollapseProps) => (
    <AsyncBoundary
        componentName="Collapse"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCollapse {...props} />
    </AsyncBoundary>
);

export default Collapse;
