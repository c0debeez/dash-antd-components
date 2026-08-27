import React from "react";
import { S2Props } from "props/s2";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyS2 = React.lazy(() => import(/* webpackChunkName: "async-s2" */ "../fragments/async/extensions/S2"));

/** AntV S2 multidimensional table with dedicated Dash interaction and lifecycle outputs. */
const S2 = (props: S2Props) => (
    <AsyncBoundary componentName="S2" group="data-display" componentProps={props as unknown as Record<string, unknown>}>
        <LazyS2 {...props} />
    </AsyncBoundary>
);

export default S2;
