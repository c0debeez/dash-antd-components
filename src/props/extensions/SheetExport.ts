import React from "react";
import { DashBaseProps } from "props/shared/dash";

export interface SheetExportProps extends DashBaseProps {
    /** Custom export trigger. When omitted, a text button with a more icon is rendered. */
    children?: React.ReactNode;
    /** Label for copying raw table data. Defaults according to the ConfigProvider locale; an explicit value takes precedence. */
    copyOriginalText?: string;
    /** Label for copying formatted table data. Defaults according to the ConfigProvider locale; an explicit value takes precedence. */
    copyFormatText?: string;
    /** Label for downloading raw table data. Defaults according to the ConfigProvider locale; an explicit value takes precedence. */
    downloadOriginalText?: string;
    /** Label for downloading formatted table data. Defaults according to the ConfigProvider locale; an explicit value takes precedence. */
    downloadFormatText?: string;
    /** CSV download filename without an extension. Defaults to sheet. */
    fileName?: string;
    /** Whether table data is generated asynchronously. Defaults to true. Named asyncExport because async is reserved in Python. */
    asyncExport?: boolean;
    /** Ant Design Dropdown configuration for the export menu. */
    dropdown?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
}
