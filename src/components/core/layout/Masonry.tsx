import React from "react";
import { MasonryProps } from "props/layout";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyMasonry = React.lazy(() => import(/* webpackChunkName: "async-display" */ "../../fragments/Masonry"));

/** Masonry */
const Masonry = (props: MasonryProps) => (
    <AsyncBoundary
        componentName="Masonry"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyMasonry {...props} />
    </AsyncBoundary>
);

export default Masonry;
