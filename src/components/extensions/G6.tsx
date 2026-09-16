import React from "react";
import { G6Props } from "props/extensions/G6";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyG6 = React.lazy(() => import(/* webpackChunkName: "async-g6" */ "../fragments/async/extensions/G6"));

/** G6 graph visualization with declarative data and Dash interaction state. */
const G6 = (props: G6Props) => (
    <AsyncBoundary componentName="G6" group="data-display" componentProps={props as unknown as Record<string, unknown>}>
        <LazyG6 {...props} />
    </AsyncBoundary>
);

export default G6;
