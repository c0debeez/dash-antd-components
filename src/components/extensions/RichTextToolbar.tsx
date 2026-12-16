import React from "react";
import type { RichTextToolbarProps } from "props/extensions/RichTextEditor";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyRichTextToolbar = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextToolbar,
    }))
);

/** Toolbar for the nearest RichTextEditor. */
const RichTextToolbar = (props: RichTextToolbarProps) => (
    <AsyncBoundary
        componentName="RichTextToolbar"
        group="extensions"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextToolbar {...props} />
    </AsyncBoundary>
);

export default RichTextToolbar;
