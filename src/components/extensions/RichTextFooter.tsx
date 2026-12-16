import React from "react";
import type { RichTextFooterProps } from "props/extensions/RichTextEditor";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyRichTextFooter = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextFooter,
    }))
);

/** Footer for the nearest RichTextEditor. */
const RichTextFooter = (props: RichTextFooterProps) => (
    <AsyncBoundary
        componentName="RichTextFooter"
        group="extensions"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextFooter {...props} />
    </AsyncBoundary>
);

export default RichTextFooter;
