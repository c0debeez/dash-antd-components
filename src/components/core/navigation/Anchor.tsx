import React from "react";
import { AnchorProps } from "props/anchor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyAnchor = React.lazy(() => import(/* webpackChunkName: "async-anchor" */ "../../fragments/Anchor"));

/** Anchor */
const Anchor = (props: AnchorProps) => (
    <AsyncBoundary
        componentName="Anchor"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyAnchor {...props} />
    </AsyncBoundary>
);

export default Anchor;
