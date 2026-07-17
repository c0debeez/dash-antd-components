import React from "react";
import { TableProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTable = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Table")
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
