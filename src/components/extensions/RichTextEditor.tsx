import React from "react";
import type { RichTextEditorProps } from "props/extensions/RichTextEditor";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyRichTextEditor = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text" */ "../fragments/RichTextEditor").then((module) => ({
        default: module.RichTextEditor,
    }))
);

/** Rich text input with HTML, JSON and Markdown support. */
const RichTextEditor = (props: RichTextEditorProps) => (
    <AsyncBoundary
        componentName="RichTextEditor"
        group="extensions"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyRichTextEditor {...props} />
    </AsyncBoundary>
);

export default RichTextEditor;
