import React from "react";
import type { RichTextFloatingMenuProps } from "props/dataEntry/RichTextEditor";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyRichTextFloatingMenu = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextFloatingMenu,
    }))
);

/** Floating Menu for the nearest RichTextEditor. */
const RichTextFloatingMenu = (props: RichTextFloatingMenuProps) => (
    <AsyncBoundary
        componentName="RichTextFloatingMenu"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextFloatingMenu {...props} />
    </AsyncBoundary>
);

export default RichTextFloatingMenu;
