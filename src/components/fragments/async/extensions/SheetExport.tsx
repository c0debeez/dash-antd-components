import React from "react";
import SheetExportImpl from "../../SheetExport";
import type { SheetExportProps } from "props/extensions/SheetExport";

/** Async forwarding entry for the S2 export menu. */
const SheetExport = (props: SheetExportProps) => <SheetExportImpl {...props} />;

export default SheetExport;
