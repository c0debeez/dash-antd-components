import React from "react";
import type { RichTextFooterProps } from "props/dataEntry/RichTextEditor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRichTextFooter = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextFooter,
    }))
);

/** Footer for the nearest RichTextEditor. */
const RichTextFooter = (props: RichTextFooterProps) => (
    <AsyncBoundary
        componentName="RichTextFooter"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextFooter {...props} />
    </AsyncBoundary>
);

export default RichTextFooter;
