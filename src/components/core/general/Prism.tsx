import React from "react";
import { PrismProps } from "props/general/Prism";

const LazyPrism = React.lazy(() => import(/* webpackChunkName: "async-prism" */ "../../fragments/Prism"));

/** Syntax-highlighted code block powered by PrismJS. */
const Prism = (props: PrismProps) => {
    const lineCount = Math.max((props.code || "").split("\n").length, 1);

    return (
        <React.Suspense
            fallback={
                <pre
                    aria-hidden
                    data-dac-async-placeholder="Prism"
                    style={{ boxSizing: "border-box", margin: 0, minHeight: `calc(${lineCount} * 1.5em + 32px)` }}
                />
            }
        >
            <LazyPrism {...props} />
        </React.Suspense>
    );
};

export default Prism;
