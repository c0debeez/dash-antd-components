import React from "react";
import { BreadcrumbProps } from "props/navigation/Breadcrumb";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyBreadcrumb = React.lazy(
    () => import(/* webpackChunkName: "async-navigation" */ "../../fragments/Breadcrumb")
);

/** Breadcrumb */
const Breadcrumb = (props: BreadcrumbProps) => (
    <AsyncBoundary
        componentName="Breadcrumb"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyBreadcrumb {...props} />
    </AsyncBoundary>
);

export default Breadcrumb;
