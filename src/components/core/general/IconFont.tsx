import React from "react";
import { IconFontProps } from "props/general/Icon";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyIconFont = React.lazy(() => import(/* webpackChunkName: "async-other" */ "../../fragments/IconFont"));

/** IconFont */
const IconFont = (props: IconFontProps) => (
    <AsyncBoundary
        componentName="IconFont"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyIconFont {...props} />
    </AsyncBoundary>
);

export default IconFont;
