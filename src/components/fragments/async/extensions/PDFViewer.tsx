import React from "react";
import type { PDFViewerProps } from "props/extensions/PDFViewer";
import PDFViewerImpl from "../../PDFViewer";

const PDFViewer = (props: PDFViewerProps) => <PDFViewerImpl {...props} />;

export default PDFViewer;
