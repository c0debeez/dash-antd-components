import React from "react";
import { ListProps } from "props/list";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyList = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/List")
);

/** List */
const List = (props: ListProps) => (
    <AsyncBoundary
        componentName="List"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyList {...props} />
    </AsyncBoundary>
);

export default List;
