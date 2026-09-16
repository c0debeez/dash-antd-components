import React from "react";
import type { S2SwitcherProps } from "props/extensions/S2Switcher";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazyS2Switcher = React.lazy(
    () => import(/* webpackChunkName: "async-s2-switcher" */ "../fragments/async/extensions/S2Switcher")
);

/** Row, column, and value field switcher for S2 sheets. */
const S2Switcher = (props: S2SwitcherProps) => (
    <AsyncBoundary
        componentName="S2Switcher"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyS2Switcher {...props} />
    </AsyncBoundary>
);

export default S2Switcher;
