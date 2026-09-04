import React from "react";
import AntdUpload from "antd/es/upload";
import { UploadDraggerProps } from "props/shared/compound";
import { UploadAdapter } from "../../Upload";

/** Upload.Dragger */
const UploadDragger = (props: UploadDraggerProps) => (
    <UploadAdapter
        component={AntdUpload.Dragger as React.ComponentType<any>} // eslint-disable-line @typescript-eslint/no-explicit-any
        dashProps={props as Parameters<typeof UploadAdapter>[0]["dashProps"]}
    />
);

export default UploadDragger;
