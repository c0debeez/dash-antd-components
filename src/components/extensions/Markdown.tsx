import { Skeleton } from "antd";
import React from "react";
import type { MarkdownProps } from "props/extensions/Markdown";

const LazyMarkdown = React.lazy(() => import(/* webpackChunkName: "async-markdown" */ "../fragments/Markdown"));

/** Streaming-friendly Markdown renderer powered by @ant-design/x-markdown. */
const Markdown = (props: MarkdownProps) => {
    const source = props.content ?? props.children ?? "";
    const lineCount = Math.max(source.split("\n").length, 1);
    const skeletonRows = Math.min(Math.max(lineCount, 2), 5);

    return (
        <React.Suspense
            fallback={
                <div
                    aria-hidden
                    data-dac-deferred-content="Markdown"
                    style={{ boxSizing: "border-box", minHeight: `calc(${lineCount} * 1.5em)` }}
                >
                    <Skeleton active title={false} paragraph={{ rows: skeletonRows }} />
                </div>
            }
        >
            <LazyMarkdown {...props} />
        </React.Suspense>
    );
};

export default Markdown;
