import React from "react";
import { SheetProps } from "props/extensions/Sheet";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazySheet = React.lazy(() => import(/* webpackChunkName: "async-sheet" */ "../fragments/async/extensions/Sheet"));

/** AntV S2 table with dedicated Dash interaction and lifecycle outputs. */
const Sheet = (props: SheetProps) => (
    <AsyncBoundary
        componentName="Sheet"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySheet {...props} />
    </AsyncBoundary>
);

export default Sheet;
