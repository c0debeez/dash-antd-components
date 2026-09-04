import React from "react";
import { GridBreakpointProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyGridBreakpoint = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/GridBreakpoint")
);

/** Exposes Grid.useBreakpoint as Dash state. */
const GridBreakpoint = (props: GridBreakpointProps) => (
    <AsyncBoundary
        componentName="GridBreakpoint"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyGridBreakpoint {...props} />
    </AsyncBoundary>
);

export default GridBreakpoint;
