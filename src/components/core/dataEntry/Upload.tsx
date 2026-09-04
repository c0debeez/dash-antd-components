import React from "react";
import { UploadProps } from "props/dataEntry/Upload";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyUpload = React.lazy(
    () => import(/* webpackChunkName: "async-form-upload" */ "../../fragments/async/dataEntry/Upload")
);

/** Upload */
const Upload = (props: UploadProps) => (
    <AsyncBoundary
        componentName="Upload"
        group="data-entry"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyUpload {...props} />
    </AsyncBoundary>
);

export default Upload;
