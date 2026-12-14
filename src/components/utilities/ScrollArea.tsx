import React from "react";
import { AsyncBoundary } from "../fragments/AsyncBoundary";
import type { ScrollAreaProps } from "props/utilities/ScrollArea";

const LazyScrollArea = React.lazy(() => import(/* webpackChunkName: "async-utilities" */ "../fragments/ScrollArea"));

/** Native scroll viewport with optional boundary counters and sticky-bottom behavior. */
const ScrollArea = (props: ScrollAreaProps) => (
    <AsyncBoundary
        componentName="ScrollArea"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyScrollArea {...props} />
    </AsyncBoundary>
);

export default ScrollArea;
