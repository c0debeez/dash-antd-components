import React from "react";
import type { SheetExportProps } from "props/extensions/SheetExport";
import { AsyncBoundary } from "../fragments/AsyncBoundary";

const LazySheetExport = React.lazy(
    () => import(/* webpackChunkName: "async-sheet-export" */ "../fragments/async/extensions/SheetExport")
);

/** Export menu for the nearest parent S2 table. */
const SheetExport = (props: SheetExportProps) => (
    <AsyncBoundary
        componentName="SheetExport"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazySheetExport {...props} />
    </AsyncBoundary>
);

export default SheetExport;
