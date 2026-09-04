import React from "react";
import { TableSummaryRowProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableSummaryRow = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/TableSummaryRow")
);

/** Table.Summary.Row */
const TableSummaryRow = (props: TableSummaryRowProps) => (
    <AsyncBoundary
        componentName="TableSummaryRow"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyTableSummaryRow {...props} />
    </AsyncBoundary>
);

export default TableSummaryRow;
