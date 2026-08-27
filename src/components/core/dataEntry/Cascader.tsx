import React from "react";
import { CascaderProps } from "props/dataEntry/Cascader";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyCascader = React.lazy(
    () => import(/* webpackChunkName: "async-cascader" */ "../../fragments/async/dataEntry/Cascader")
);

/** Cascader */
const Cascader = (props: CascaderProps) => (
    <AsyncBoundary
        componentName="Cascader"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyCascader {...props} />
    </AsyncBoundary>
);

export default Cascader;
