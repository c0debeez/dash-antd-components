import React from "react";
import { PopconfirmProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyPopconfirm = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Popconfirm"));

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => (
    <AsyncBoundary
        componentName="Popconfirm"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={<>{props.children}</>}
    >
        <LazyPopconfirm {...props} />
    </AsyncBoundary>
);

export default Popconfirm;
