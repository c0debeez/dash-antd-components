import React from "react";
import { ModalProps } from "props/feedback";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyModal = React.lazy(() => import(/* webpackChunkName: "async-feedback" */ "../../fragments/Modal"));

/** Modal */
const Modal = (props: ModalProps) => (
    <AsyncBoundary
        componentName="Modal"
        group="feedback"
        componentProps={props as unknown as Record<string, unknown>}
        fallback={null}
    >
        <LazyModal {...props} />
    </AsyncBoundary>
);

export default Modal;
