import React from "react";
import AntdTree from "antd/es/tree";
import { DirectoryTreeProps } from "props/dataDisplay/DirectoryTree";
import { useTreeProps, useTreeScroll } from "./Tree";
import { getLoadingState } from "utils/dash3";

const DirectoryTree = (props: DirectoryTreeProps) => {
    const ref = useTreeScroll(props.scrollTo);
    return (
        <AntdTree.DirectoryTree
            {...useTreeProps(props)}
            ref={ref}
            expandAction={props.expandAction}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
        />
    );
};
export default DirectoryTree;
