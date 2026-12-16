import React from "react";
import { Runtime } from "./richText/Runtime";
import type { Props } from "./richText/context";
export * from "./richText/Controls";
export * from "./richText/Parts";

const MarkdownEditor = React.lazy(() =>
    import(/* webpackChunkName: "async-rich-text-markdown" */ "@tiptap/markdown").then(({ Markdown }) => ({
        default: (props: Props) => <Runtime {...props} markdown={Markdown} />,
    }))
);
export function RichTextEditor(props: Props) {
    return props.format === "markdown" ? <MarkdownEditor {...props} /> : <Runtime {...props} />;
}
