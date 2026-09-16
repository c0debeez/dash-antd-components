import React from "react";
import { X6Props } from "props/extensions/X6";
import { setPersistence } from "utils/dash3";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyX6 = React.lazy(() => import(/* webpackChunkName: "async-x6" */ "../fragments/async/extensions/X6"));

/** X6 diagram editor with JSON data, built-in editing tools, and Dash callbacks. */
const X6 = (props: X6Props) => (
    <AsyncBoundary componentName="X6" group="data-display" componentProps={props as unknown as Record<string, unknown>}>
        <LazyX6 {...props} />
    </AsyncBoundary>
);

setPersistence(X6, ["data"]);
export default X6;
