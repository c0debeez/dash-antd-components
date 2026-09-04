import React from "react";
import { ImgCropProps } from "props/other";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyImgCrop = React.lazy(
    () => import(/* webpackChunkName: "async-form-upload" */ "../../fragments/async/other/ImgCrop")
);

/** ImgCrop */
const ImgCrop = (props: ImgCropProps) => (
    <AsyncBoundary componentName="ImgCrop" group="other" componentProps={props as unknown as Record<string, unknown>}>
        <LazyImgCrop {...props} />
    </AsyncBoundary>
);

export default ImgCrop;
