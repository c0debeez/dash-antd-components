import React from "react";
import { BorderBeamProps } from "props/other";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBorderBeam = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../../fragments/BorderBeam"));

/** BorderBeam */
const BorderBeam = (props: BorderBeamProps) => (
    <AsyncBoundary
        componentName="BorderBeam"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyBorderBeam {...props} />
    </AsyncBoundary>
);

export default BorderBeam;
