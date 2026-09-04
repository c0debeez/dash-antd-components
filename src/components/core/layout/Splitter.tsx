import React from "react";
import { SplitterProps } from "props/layout";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazySplitter = React.lazy(() => import(/* webpackChunkName: "async-display" */ "../../fragments/Splitter"));

/** Splitter */
const Splitter = (props: SplitterProps) => (
    <AsyncBoundary
        componentName="Splitter"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySplitter {...props} />
    </AsyncBoundary>
);

export default Splitter;
