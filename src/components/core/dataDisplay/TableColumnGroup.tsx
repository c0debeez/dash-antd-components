import React from "react";
import { TableColumnGroupProps } from "props/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableColumnGroup = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/TableColumnGroup")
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
