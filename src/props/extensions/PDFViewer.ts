import type { DashBaseProps } from "props/shared/dash";

/** URL paths for PDF.js resources needed by some documents. */
export interface PDFResourceOptions {
    /** Base URL for character maps, with a trailing slash. */
    cMapUrl?: string;
    /** Base URL for PDF.js WASM assets, with a trailing slash. */
    wasmUrl?: string;
    /** Base URL for standard font files, with a trailing slash. */
    standardFontDataUrl?: string;
}

/** Display one page of an existing PDF. Compose navigation with Dash controls. */
export interface PDFViewerProps extends DashBaseProps {
    /** URL of the PDF. Prefer a server URL to a large data URI. */
    src: string;
    /** One-based page number to display. Defaults to 1. */
    pageNumber?: number;
    /** Multiplier for the page width fitted to the component. Defaults to 1. */
    scale?: number;
    /** Clockwise page rotation (0, 90, 180 or 270 degrees). Defaults to the PDF page rotation. */
    rotate?: number;
    /** Whether selectable text is rendered. Defaults to true. */
    renderTextLayer?: boolean;
    /** Whether links and other annotations are rendered. Defaults to true. */
    renderAnnotationLayer?: boolean;
    /** Whether PDF form controls are rendered. Requires renderAnnotationLayer. Defaults to false. */
    renderForms?: boolean;
    /** Allowed PDF.js resource URLs. Does not accept request headers or credentials. */
    resourceOptions?: PDFResourceOptions;
    /** Page count of the loaded document. Read-only. */
    numPages?: number | null;
    /** Short error message when the document or page fails to load. Read-only. */
    error?: string | null;
    /** Last PDF checkbox change. Text field contents stay in the browser. Read-only. */
    formEvent?: { name: string; checked: boolean; pageNumber: number; timestamp: number } | null;
}
