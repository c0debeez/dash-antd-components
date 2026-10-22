import React from "react";
import type { PDFViewerProps } from "props/extensions/PDFViewer";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyPDFViewer = React.lazy(
    () => import(/* webpackChunkName: "async-pdf-viewer" */ "../fragments/async/extensions/PDFViewer")
);

/** Read an existing PDF one page at a time. */
const PDFViewer = (props: PDFViewerProps) => (
    <AsyncBoundary
        componentName="PDFViewer"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyPDFViewer {...props} />
    </AsyncBoundary>
);

export default PDFViewer;
