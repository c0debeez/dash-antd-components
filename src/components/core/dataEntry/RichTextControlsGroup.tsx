import React from "react";
import type { RichTextControlsGroupProps } from "props/dataEntry/RichTextEditor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRichTextControlsGroup = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextControlsGroup,
    }))
);

/** Controls Group for the nearest RichTextEditor. */
const RichTextControlsGroup = (props: RichTextControlsGroupProps) => (
    <AsyncBoundary
        componentName="RichTextControlsGroup"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextControlsGroup {...props} />
    </AsyncBoundary>
);

export default RichTextControlsGroup;
