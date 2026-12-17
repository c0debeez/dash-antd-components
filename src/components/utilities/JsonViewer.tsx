import React from "react";
import type { JsonViewerProps } from "props/utilities/JsonViewer";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyJsonViewer = React.lazy(() => import(/* webpackChunkName: "async-json-viewer" */ "../fragments/JsonViewer"));

/** View read-only JSON as expandable code with line numbers, path highlights and copy controls. */
const JsonViewer = (props: JsonViewerProps) => (
    <AsyncBoundary
        componentName="JsonViewer"
        group="other"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyJsonViewer {...props} />
    </AsyncBoundary>
);

export default JsonViewer;
