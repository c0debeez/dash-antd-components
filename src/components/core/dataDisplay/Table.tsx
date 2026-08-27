import React from "react";
import { TableProps } from "props/dataDisplay/Table";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTable = React.lazy(
    () => import(/* webpackChunkName: "async-table" */ "../../fragments/async/dataDisplay/Table")
);

/** Table */
const Table = (props: TableProps) => (
    <AsyncBoundary
        componentName="Table"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTable {...props} />
    </AsyncBoundary>
);

export default Table;
