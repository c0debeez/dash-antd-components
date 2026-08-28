import React from "react";
import ImagePreviewGroupComponent from "../../fragments/async/dataDisplay/ImagePreviewGroup";
import { ImagePreviewGroupProps } from "props/dataDisplay/ImagePreviewGroup";

/** Coordinates previews for multiple Image children. */
const ImagePreviewGroup = (props: ImagePreviewGroupProps) => <ImagePreviewGroupComponent {...props} />;

export default ImagePreviewGroup;
