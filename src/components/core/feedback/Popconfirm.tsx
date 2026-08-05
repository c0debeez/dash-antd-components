import React from "react";
import { PopconfirmProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyPopconfirm = React.lazy(() => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Popconfirm"));

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => (
    <AsyncBoundary
        componentName="Popconfirm"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyPopconfirm {...props} />
    </AsyncBoundary>
);

export default Popconfirm;
