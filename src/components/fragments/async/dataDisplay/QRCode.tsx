import React from "react";
import { QRCodeProps } from "props/dataDisplay";

import QRCodeComponent from "../../QRCode";

/** QRCode */
const QRCode = (props: QRCodeProps) => <QRCodeComponent {...props} />;

export default QRCode;
