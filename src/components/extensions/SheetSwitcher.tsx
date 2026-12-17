import React from "react";
import type { SheetSwitcherProps } from "props/extensions/SheetSwitcher";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazySheetSwitcher = React.lazy(
    () => import(/* webpackChunkName: "async-sheet-switcher" */ "../fragments/async/extensions/SheetSwitcher")
);

/** Row, column, and value field switcher for S2 sheets. */
const SheetSwitcher = (props: SheetSwitcherProps) => (
    <AsyncBoundary
        componentName="SheetSwitcher"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySheetSwitcher {...props} />
    </AsyncBoundary>
);

export default SheetSwitcher;
