import React from "react";
import type { RichTextControlProps } from "props/dataEntry/RichTextEditor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRichTextControl = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextControl,
    }))
);

/** Control for the nearest RichTextEditor. */
const RichTextControl = (props: RichTextControlProps) => (
    <AsyncBoundary
        componentName="RichTextControl"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextControl {...props} />
    </AsyncBoundary>
);

export default RichTextControl;
