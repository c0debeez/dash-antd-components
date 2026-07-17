import React from "react";
import { ModalConfirmProps } from "props/antd";
import ModalConfirmComponent from "../../fragments/ModalConfirm";

/** Dash bridge for Ant Design's hook-based functional modal methods. */
const ModalConfirm = (props: ModalConfirmProps) => <ModalConfirmComponent {...props} />;

export default ModalConfirm;
