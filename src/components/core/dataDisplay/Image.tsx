import React from "react";
import { ImageProps } from "props/dataDisplay";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyImage = React.lazy(
    () => import(/* webpackChunkName: "async-data-display" */ "../../fragments/async/dataDisplay/Image")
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
