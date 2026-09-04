import React from "react";
import { SpinProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySpin = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Spin"));

/** Spin */
const Spin = (props: SpinProps) => (
    <AsyncBoundary
        componentName="Spin"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySpin {...props} />
    </AsyncBoundary>
);

export default Spin;
