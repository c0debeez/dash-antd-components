import React from "react";
import { QRCodeProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyQRCode = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/QRCode")
);

/** QRCode */
const QRCode = (props: QRCodeProps) => (
    <AsyncBoundary
        componentName="QRCode"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyQRCode {...props} />
    </AsyncBoundary>
);

export default QRCode;
