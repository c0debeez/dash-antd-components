import React from "react";
import { DirectoryTreeProps } from "props/dataDisplay/DirectoryTree";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyDirectoryTree = React.lazy(
    () => import(/* webpackChunkName: "async-tree" */ "../../fragments/async/dataDisplay/DirectoryTree")
);

/** File-system-style tree with click or double-click expansion. */
const DirectoryTree = (props: DirectoryTreeProps) => (
    <AsyncBoundary
        componentName="DirectoryTree"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyDirectoryTree {...props} />
    </AsyncBoundary>
);

export default DirectoryTree;
