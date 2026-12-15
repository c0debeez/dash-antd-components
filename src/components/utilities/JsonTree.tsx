import React from "react";
import type { JsonTreeProps } from "props/utilities/JsonTree";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyJsonTree = React.lazy(() => import(/* webpackChunkName: "async-json-tree" */ "../fragments/JsonTree"));

/** Inspect, search and edit JSON values using JSON Pointer paths. */
const JsonTree = (props: JsonTreeProps) => (
    <AsyncBoundary
        componentName="JsonTree"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyJsonTree {...props} />
    </AsyncBoundary>
);

export default JsonTree;
