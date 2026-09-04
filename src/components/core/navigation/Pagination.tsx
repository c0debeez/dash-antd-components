import React from "react";
import { PaginationProps } from "props/navigation";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyPagination = React.lazy(
    () => import(/* webpackChunkName: "async-navigation" */ "../../fragments/Pagination")
);

/** Pagination */
const Pagination = (props: PaginationProps) => (
    <AsyncBoundary
        componentName="Pagination"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyPagination {...props} />
    </AsyncBoundary>
);

export default Pagination;
