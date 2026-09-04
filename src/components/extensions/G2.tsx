import React from "react";
import { G2Props } from "props/extensions/G2";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyG2 = React.lazy(() => import(/* webpackChunkName: "async-g2" */ "../fragments/async/extensions/G2"));

/** Declarative G2 visualization with Dash-compatible interaction properties. */
const G2 = (props: G2Props) => (
    <AsyncBoundary componentName="G2" group="data-display" componentProps={props as unknown as Record<string, unknown>}>
        <LazyG2 {...props} />
    </AsyncBoundary>
);

export default G2;
