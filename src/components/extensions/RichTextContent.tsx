import React from "react";
import type { RichTextContentProps } from "props/extensions/RichTextEditor";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyRichTextContent = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextContent,
    }))
);

/** Content for the nearest RichTextEditor. */
const RichTextContent = (props: RichTextContentProps) => (
    <AsyncBoundary
        componentName="RichTextContent"
        group="extensions"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextContent {...props} />
    </AsyncBoundary>
);

export default RichTextContent;
