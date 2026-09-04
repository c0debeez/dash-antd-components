import React from "react";
import { ImageProps } from "props/dataDisplay/Image";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyImage = React.lazy(
    () => import(/* webpackChunkName: "async-media" */ "../../fragments/async/dataDisplay/Image")
);

/** Image */
const Image = (props: ImageProps) => (
    <AsyncBoundary
        componentName="Image"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyImage {...props} />
    </AsyncBoundary>
);

export default Image;
