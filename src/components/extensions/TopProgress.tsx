import React from "react";
import { TopProgressProps } from "props/extensions/TopProgress";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyTopProgress = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../fragments/TopProgress"));

/** TopProgress */
const TopProgress = (props: TopProgressProps) => (
    <AsyncBoundary
        componentName="TopProgress"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyTopProgress {...props} />
    </AsyncBoundary>
);

export default TopProgress;
