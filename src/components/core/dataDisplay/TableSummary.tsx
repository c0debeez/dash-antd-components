import React from "react";
import { TableSummaryProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableSummary = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/TableSummary")
);

/** Table.Summary */
const TableSummary = (props: TableSummaryProps) => (
    <AsyncBoundary
        componentName="TableSummary"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyTableSummary {...props} />
    </AsyncBoundary>
);

export default TableSummary;
