import React from "react";
import { L7Props } from "props/extensions/L7";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyL7 = React.lazy(() => import(/* webpackChunkName: "async-l7" */ "../fragments/async/extensions/L7"));

/** Declarative AntV L7 geospatial layers with Dash interaction state. */
const L7 = (props: L7Props) => (
    <AsyncBoundary componentName="L7" group="data-display" componentProps={props as unknown as Record<string, unknown>}>
        <LazyL7 {...props} />
    </AsyncBoundary>
);

export default L7;
