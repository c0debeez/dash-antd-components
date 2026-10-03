import { Skeleton } from "antd";
import React from "react";
import type { MarkdownProps } from "props/extensions/Markdown";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyMarkdown = React.lazy(() => import(/* webpackChunkName: "async-markdown" */ "../fragments/Markdown"));

/** Streaming-friendly Markdown renderer powered by @ant-design/x-markdown. */
const Markdown = (props: MarkdownProps) => {
    const source = props.content ?? props.children ?? "";
    const lineCount = Math.max(source.split("\n").length, 1);
    const skeletonRows = Math.min(Math.max(lineCount, 2), 5);

    return (
        <AsyncBoundary
            componentName="Markdown"
            group="data-display"
            componentProps={props as unknown as Record<string, unknown>}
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
        </AsyncBoundary>
    );
};

export default Markdown;
