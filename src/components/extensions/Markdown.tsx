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
                    style={{
                        boxSizing: "border-box",
                        display: "flex",
                        flexDirection: "column",
                        gap: 10,
                        minHeight: `calc(${lineCount} * 1.5em)`,
                        padding: "4px 0",
                    }}
                >
                    {Array.from({ length: skeletonRows }, (_, index) => (
                        <span
                            key={index}
                            style={{
                                display: "block",
                                height: 14,
                                width: index === skeletonRows - 1 ? "62%" : "100%",
                                borderRadius: 4,
                                background: "rgba(128, 128, 128, 0.14)",
                            }}
                        />
                    ))}
                </div>
            }
        >
            <LazyMarkdown {...props} />
        </AsyncBoundary>
    );
};

export default Markdown;
