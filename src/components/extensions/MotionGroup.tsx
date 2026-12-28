import React from "react";
import { MotionGroupProps } from "props/extensions/MotionGroup";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyMotionGroup = React.lazy(
    () => import(/* webpackChunkName: "async-motion" */ "../fragments/motion/MotionGroup")
);

/** Animate keyed list insertions, removals and layout changes. */
const MotionGroup = (props: MotionGroupProps) => (
    <AsyncBoundary
        componentName="MotionGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMotionGroup {...props} />
    </AsyncBoundary>
);

export default MotionGroup;
