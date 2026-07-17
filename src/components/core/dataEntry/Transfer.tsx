import React from "react";
import { TransferProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyTransfer = React.lazy(
    () => import(/* webpackChunkName: "async-data-entry" */ "../../fragments/async/dataEntry/Transfer")
);

/** Transfer */
const Transfer = (props: TransferProps) => (
    <AsyncBoundary
        componentName="Transfer"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyTransfer {...props} />
    </AsyncBoundary>
);

export default Transfer;
