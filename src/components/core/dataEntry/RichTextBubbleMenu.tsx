import React from "react";
import type { RichTextBubbleMenuProps } from "props/dataEntry/RichTextEditor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRichTextBubbleMenu = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextBubbleMenu,
    }))
);

/** Bubble Menu for the nearest RichTextEditor. */
const RichTextBubbleMenu = (props: RichTextBubbleMenuProps) => (
    <AsyncBoundary
        componentName="RichTextBubbleMenu"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextBubbleMenu {...props} />
    </AsyncBoundary>
);

export default RichTextBubbleMenu;
