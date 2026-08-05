import React from "react";
import { ListItemMetaProps } from "props/list";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyListItemMeta = React.lazy(
    () => import(/* webpackChunkName: "async-display" */ "../../fragments/async/dataDisplay/ListItemMeta")
);

/** List item metadata */
const ListItemMeta = (props: ListItemMetaProps) => (
    <AsyncBoundary
        componentName="ListItemMeta"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyListItemMeta {...props} />
    </AsyncBoundary>
);

export default ListItemMeta;
