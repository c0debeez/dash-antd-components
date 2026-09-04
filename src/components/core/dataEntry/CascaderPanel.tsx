import React from "react";
import { CascaderPanelProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCascaderPanel = React.lazy(
    () => import(/* webpackChunkName: "async-select" */ "../../fragments/async/dataEntry/CascaderPanel")
);

/** Cascader.Panel */
const CascaderPanel = (props: CascaderPanelProps) => (
    <AsyncBoundary
        componentName="CascaderPanel"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCascaderPanel {...props} />
    </AsyncBoundary>
);

export default CascaderPanel;
