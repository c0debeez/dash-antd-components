import React from "react";
import { TableColumnGroupProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableColumnGroup = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/TableColumnGroup")
);

/** Table.ColumnGroup */
const TableColumnGroup = (props: TableColumnGroupProps) => (
    <AsyncBoundary
        componentName="TableColumnGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTableColumnGroup {...props} />
    </AsyncBoundary>
);

export default TableColumnGroup;
