import React from "react";
import { ModalConfirmProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyModalConfirm = React.lazy(
    () => import(/* webpackChunkName: "async-overlay" */ "../../fragments/ModalConfirm")
);

/** Dash bridge for Ant Design's hook-based functional modal methods. */
const ModalConfirm = (props: ModalConfirmProps) => (
    <AsyncBoundary
        componentName="ModalConfirm"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyModalConfirm {...props} />
    </AsyncBoundary>
);

export default ModalConfirm;
