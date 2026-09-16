import React from "react";
import type { S2ExportProps } from "props/extensions/S2Export";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyS2Export = React.lazy(
    () => import(/* webpackChunkName: "async-s2-export" */ "../fragments/async/extensions/S2Export")
);

/** Export menu for the nearest parent S2 table. */
const S2Export = (props: S2ExportProps) => (
    <AsyncBoundary
        componentName="S2Export"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyS2Export {...props} />
    </AsyncBoundary>
);

export default S2Export;
