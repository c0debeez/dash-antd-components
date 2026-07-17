import React from "react";
import ImagePreviewGroupComponent from "../../ImagePreviewGroup";
import { ImagePreviewGroupProps } from "props/dataDisplay";

/** Coordinates previews for multiple Image children. */
const ImagePreviewGroup = (props: ImagePreviewGroupProps) => <ImagePreviewGroupComponent {...props} />;
export default ImagePreviewGroup;
