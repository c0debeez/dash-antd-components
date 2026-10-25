import { theme } from "antd";
import React, { useCallback, useEffect, useMemo, useRef, useState } from "react";
import { Document, Page, pdfjs } from "react-pdf";
import type { PDFViewerProps } from "props/extensions/PDFViewer";
import { getLoadingState } from "utils/dash3";
import "react-pdf/dist/Page/AnnotationLayer.css";
import "react-pdf/dist/Page/TextLayer.css";

pdfjs.GlobalWorkerOptions.workerSrc = new URL("pdfjs-dist/build/pdf.worker.min.mjs", import.meta.url).toString();

const PDFViewer = ({
    src,
    pageNumber = 1,
    scale = 1,
    rotate,
    renderTextLayer = true,
    renderAnnotationLayer = true,
    renderForms = false,
    resourceOptions,
    numPages: _numPages,
    error: _error,
    formEvent: _formEvent,
    id,
    className,
    style,
    tabIndex,
    role,
    dir,
    lang,
    hidden,
    loading_state,
    setProps,
    ...otherProps
}: PDFViewerProps) => {
    void [_numPages, _error, _formEvent];
    const { token } = theme.useToken();
    const rootRef = useRef<HTMLDivElement>(null);
    const sourceRef = useRef(src);
    const pageNumberRef = useRef(pageNumber);
    const failedPageRef = useRef<{ src: string; pageNumber: number } | null>(null);
    const setPropsRef = useRef(setProps);
    const [width, setWidth] = useState(0);
    const [pageCount, setPageCount] = useState<number | null>(null);
    const [documentError, setDocumentError] = useState<string | null>(null);
    const [pageError, setPageError] = useState<string | null>(null);
    sourceRef.current = src;
    pageNumberRef.current = pageNumber;
    setPropsRef.current = setProps;

    const { cMapUrl, wasmUrl, standardFontDataUrl } = resourceOptions || {};
    const documentOptions = useMemo(() => {
        return cMapUrl || wasmUrl || standardFontDataUrl ? { cMapUrl, wasmUrl, standardFontDataUrl } : undefined;
    }, [cMapUrl, wasmUrl, standardFontDataUrl]);

    useEffect(() => {
        const node = rootRef.current;
        if (!node) return undefined;
        const observer = new ResizeObserver(() => setWidth(Math.max(0, node.clientWidth - 24)));
        observer.observe(node);
        setWidth(Math.max(0, node.clientWidth - 24));
        return () => observer.disconnect();
    }, []);

    useEffect(() => {
        setPageCount(null);
        setDocumentError(null);
        setPageError(null);
        failedPageRef.current = null;
        if (id) setPropsRef.current?.({ numPages: null, error: null });
    }, [documentOptions, id, src]);

    useEffect(() => {
        setPageError(null);
        const failedPage = failedPageRef.current;
        if (failedPage && (failedPage.src !== src || failedPage.pageNumber !== pageNumber)) {
            failedPageRef.current = null;
            if (id) setPropsRef.current?.({ error: null });
        }
    }, [id, pageNumber, src]);

    const onLoadSuccess = useCallback(
        ({ numPages }: { numPages: number }) => {
            if (sourceRef.current !== src) return;
            setPageCount(numPages);
            setDocumentError(null);
            if (id) setPropsRef.current?.({ numPages, error: null });
        },
        [id, src]
    );
    const onDocumentError = useCallback(
        (reason: Error) => {
            if (sourceRef.current !== src) return;
            const message = reason.message || "Failed to load PDF.";
            setPageCount(null);
            setDocumentError(message);
            setPageError(null);
            failedPageRef.current = null;
            if (id) setPropsRef.current?.({ numPages: null, error: message });
        },
        [id, src]
    );
    const onPageError = useCallback(
        (reason: Error) => {
            if (sourceRef.current !== src || pageNumberRef.current !== pageNumber) return;
            const message = reason.message || "Failed to load page.";
            setPageError(message);
            failedPageRef.current = { src, pageNumber };
            if (id) setPropsRef.current?.({ error: message });
        },
        [id, pageNumber, src]
    );

    useEffect(() => {
        const node = rootRef.current;
        if (!node || !renderForms || !renderAnnotationLayer) return undefined;
        const onFormChange = (event: Event) => {
            const target = event.target;
            if (
                !(target instanceof HTMLInputElement) ||
                target.type !== "checkbox" ||
                !target.closest(".annotationLayer") ||
                !target.name
            ) {
                return;
            }
            setPropsRef.current?.({
                formEvent: {
                    name: target.name,
                    checked: target.checked,
                    pageNumber: pageNumberRef.current,
                    timestamp: Date.now(),
                },
            });
        };
        node.addEventListener("change", onFormChange, true);
        return () => node.removeEventListener("change", onFormChange, true);
    }, [renderAnnotationLayer, renderForms]);

    const forwardedAttributes = Object.fromEntries(
        Object.entries(otherProps).filter(
            ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
        )
    );
    const requestedPage = Number.isInteger(pageNumber) ? pageNumber : 0;
    const validPage = requestedPage >= 1 && (pageCount === null || requestedPage <= pageCount);
    const pageWidth =
        width > 0 ? Math.max(1, Math.floor(width * (Number.isFinite(scale) && scale > 0 ? scale : 1))) : 0;

    return (
        <div
            {...forwardedAttributes}
            ref={rootRef}
            id={id}
            className={className}
            style={{
                boxSizing: "border-box",
                width: "100%",
                height: 640,
                overflow: "auto",
                padding: 12,
                background: token.colorBgLayout,
                color: token.colorText,
                ...style,
            }}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {src ? (
                <Document
                    key={src}
                    suspense={false}
                    file={src}
                    options={documentOptions}
                    loading={<div role="status">Loading PDF...</div>}
                    error={null}
                    onLoadSuccess={onLoadSuccess}
                    onLoadError={onDocumentError}
                    onSourceError={onDocumentError}
                >
                    {documentError || pageError ? (
                        <div role="alert">{documentError || pageError}</div>
                    ) : !validPage ? (
                        <div role="alert">Page number is outside the document.</div>
                    ) : pageWidth > 0 ? (
                        <Page
                            pageNumber={requestedPage}
                            width={pageWidth}
                            rotate={rotate}
                            renderTextLayer={renderTextLayer}
                            renderAnnotationLayer={renderAnnotationLayer}
                            renderForms={renderForms}
                            loading={<div role="status">Loading page...</div>}
                            onLoadError={onPageError}
                            onRenderError={onPageError}
                        />
                    ) : null}
                </Document>
            ) : (
                <div role="status">No PDF source.</div>
            )}
        </div>
    );
};

export default PDFViewer;
