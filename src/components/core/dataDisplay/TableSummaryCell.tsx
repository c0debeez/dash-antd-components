import React from "react";
import { TableSummaryCellProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableSummaryCell = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/TableSummaryCell")
);

/** Table.Summary.Cell */
const TableSummaryCell = (props: TableSummaryCellProps) => (
    <AsyncBoundary
        componentName="TableSummaryCell"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyTableSummaryCell {...props} />
    </AsyncBoundary>
);

export default TableSummaryCell;
