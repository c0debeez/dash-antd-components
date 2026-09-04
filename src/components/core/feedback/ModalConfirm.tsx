import React from "react";
import { ModalConfirmProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyModalConfirm = React.lazy(
    () => import(/* webpackChunkName: "async-feedback" */ "../../fragments/ModalConfirm")
);

/** Dash bridge for Ant Design's hook-based functional modal methods. */
const ModalConfirm = (props: ModalConfirmProps) => (
    <AsyncBoundary
        componentName="ModalConfirm"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyModalConfirm {...props} />
    </AsyncBoundary>
);

export default ModalConfirm;
