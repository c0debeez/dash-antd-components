import React from "react";
import S2ExportImpl from "../../S2Export";
import type { S2ExportProps } from "props/extensions/S2Export";

/** Async forwarding entry for the S2 export menu. */
const S2Export = (props: S2ExportProps) => <S2ExportImpl {...props} />;

export default S2Export;
