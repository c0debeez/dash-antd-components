import React from "react";
import { TooltipProps } from "props/dataDisplay/Tooltip";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTooltip = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Tooltip"));

/** Tooltip */
const Tooltip = (props: TooltipProps) => (
    <AsyncBoundary
        componentName="Tooltip"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={<>{props.children}</>}
    >
        <LazyTooltip {...props} />
    </AsyncBoundary>
);

export default Tooltip;
