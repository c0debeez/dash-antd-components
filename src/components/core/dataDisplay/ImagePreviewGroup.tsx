import React from "react";
import { ImagePreviewGroupProps } from "props/dataDisplay/ImagePreviewGroup";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyImagePreviewGroup = React.lazy(
    () => import(/* webpackChunkName: "async-media" */ "../../fragments/async/dataDisplay/ImagePreviewGroup")
);

/** Coordinates previews for multiple Image children. */
const ImagePreviewGroup = (props: ImagePreviewGroupProps) => (
    <AsyncBoundary
        componentName="ImagePreviewGroup"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyImagePreviewGroup {...props} />
    </AsyncBoundary>
);

export default ImagePreviewGroup;
