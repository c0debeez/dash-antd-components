import React from "react";
import { ModalProps } from "props/antd";
import { AsyncBoundary } from "../../fragments/AsyncBoundary";

const LazyModal = React.lazy(() => import(/* webpackChunkName: "async-overlay" */ "../../fragments/Modal"));

/** Modal */
const Modal = (props: ModalProps) => (
    <AsyncBoundary
        componentName="Modal"
        group="data-display"
        componentProps={props as unknown as Record<string, unknown>}
    >
        <LazyModal {...props} />
    </AsyncBoundary>
);

export default Modal;
