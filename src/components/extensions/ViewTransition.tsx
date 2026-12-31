import React from "react";
import { ViewTransitionProps } from "props/extensions/ViewTransition";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyViewTransition = React.lazy(
    () => import(/* webpackChunkName: "async-motion" */ "../fragments/motion/ViewTransition")
);

/** Animate a synchronous client-side update with runTransition. */
const ViewTransition = (props: ViewTransitionProps) => (
    <AsyncBoundary
        componentName="ViewTransition"
        fallback={React.Children.count(props.children) ? undefined : null}
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyViewTransition {...props} />
    </AsyncBoundary>
);

export default ViewTransition;
