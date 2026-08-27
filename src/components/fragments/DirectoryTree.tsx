import React from "react";
import AntdTree from "antd/es/tree";
import { DirectoryTreeProps } from "props/dataDisplay/DirectoryTree";
import { useTreeProps } from "./Tree";
import { getLoadingState } from "utils/dash3";

const DirectoryTree = (props: DirectoryTreeProps) => (
    <AntdTree.DirectoryTree
        {...useTreeProps(props)}
        expandAction={props.expandAction}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    />
);
export default DirectoryTree;
