import React from "react";
import { HighlightProps } from "props/general/Highlight";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyHighlight = React.lazy(() => import(/* webpackChunkName: "async-highlight" */ "../../fragments/Highlight"));

/** Syntax-highlighted code block powered by prism-react-renderer. */
const Highlight = (props: HighlightProps) => {
    const lineCount = Math.max((props.code || "").split("\n").length, 1);

    return (
        <AsyncBoundary
            componentName="Highlight"
            group="data-display"
            componentProps={props as unknown as Record<string, unknown>}
            fallback={
                <pre
                    aria-hidden
                    data-dac-async-placeholder="Highlight"
                    style={{ boxSizing: "border-box", margin: 0, minHeight: `calc(${lineCount} * 1.5em + 32px)` }}
                />
            }
        >
            <LazyHighlight {...props} />
        </AsyncBoundary>
    );
};

export default Highlight;
