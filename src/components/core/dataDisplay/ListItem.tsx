import React from "react";
import { ListItemProps } from "props/list";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyListItem = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/ListItem")
);

/** List item */
const ListItem = (props: ListItemProps) => (
    <AsyncBoundary
        componentName="ListItem"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyListItem {...props} />
    </AsyncBoundary>
);

export default ListItem;
