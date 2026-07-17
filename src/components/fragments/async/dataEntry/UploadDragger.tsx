import React from "react";
import AntdUpload from "antd/es/upload";
import { UploadDraggerProps } from "props/compound";
import { Compound } from "../../Compound";
/** Upload.Dragger */
const UploadDragger = (props: UploadDraggerProps) => (
    <Compound component={AntdUpload.Dragger} dashProps={props} eventMode="upload" />
);
export default UploadDragger;
