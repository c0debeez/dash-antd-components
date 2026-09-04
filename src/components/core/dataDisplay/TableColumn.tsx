import React from "react";
import { TableColumnProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTableColumn = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/TableColumn")
);

/** Table.Column */
const TableColumn = (props: TableColumnProps) => (
    <AsyncBoundary
        componentName="TableColumn"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTableColumn {...props} />
    </AsyncBoundary>
);

export default TableColumn;
