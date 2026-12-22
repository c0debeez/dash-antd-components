import React from "react";
import { PopoverProps } from "props/dataDisplay/Popover";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyPopover = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Popover"));

/** Popover */
const Popover = (props: PopoverProps) => (
    <AsyncBoundary
        componentName="Popover"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={<>{props.children}</>}
    >
        <LazyPopover {...props} />
    </AsyncBoundary>
);

export default Popover;
