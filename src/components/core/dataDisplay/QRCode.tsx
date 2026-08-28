import React from "react";
import QRCodeComponent from "../../fragments/async/dataDisplay/QRCode";
import { QRCodeProps } from "props/dataDisplay/QRCode";

/** QRCode */
const QRCode = (props: QRCodeProps) => <QRCodeComponent {...props} />;

export default QRCode;
