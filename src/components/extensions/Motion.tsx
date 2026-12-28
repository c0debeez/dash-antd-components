import React from "react";
import { MotionProps } from "props/extensions/Motion";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyMotion = React.lazy(() => import(/* webpackChunkName: "async-motion" */ "../fragments/motion/Motion"));

/** Animate visibility, viewport entry and interactive states. */
const Motion = (props: MotionProps) => (
    <AsyncBoundary
        componentName="Motion"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMotion {...props} />
    </AsyncBoundary>
);

export default Motion;
