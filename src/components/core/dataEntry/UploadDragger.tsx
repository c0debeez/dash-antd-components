import React from "react";
import { UploadDraggerProps } from "props/shared/compound";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyUploadDragger = React.lazy(
    () => import(/* webpackChunkName: "async-form-upload" */ "../../fragments/async/dataEntry/UploadDragger")
);

/** Upload.Dragger */
const UploadDragger = (props: UploadDraggerProps) => (
    <AsyncBoundary
        componentName="UploadDragger"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyUploadDragger {...props} />
    </AsyncBoundary>
);

export default UploadDragger;
