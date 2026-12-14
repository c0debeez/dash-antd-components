import ApartmentOutlined from "@ant-design/icons/ApartmentOutlined";
import DownloadOutlined from "@ant-design/icons/DownloadOutlined";
import { Button, theme } from "antd";
import React, { useEffect, useRef, useState } from "react";
import type { MermaidProps } from "props/extensions/Mermaid";
import { downloadBlob } from "utils/browserDownload";
import { getLoadingState } from "utils/dash3";
import { getHighlightRootStyle, HighlightedCode, resolveHighlightTheme } from "utils/highlight";
import { omit } from "utils/object";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { downloadPng, renderDiagram } from "./mermaidRenderer";
import "./Highlight.css";

const Mermaid = ({
    code = "",
    view = "diagram",
    showToolbar = true,
    filename = "mermaid",
    ariaLabel,
    loading_state,
    setProps,
    ...others
}: MermaidProps) => {
    const { token } = theme.useToken();

    const source = view === "source";
    const container = useRef<HTMLDivElement>(null);
    const gantt = /^\s*gantt\s*$/im.test(code);
    const [width, setWidth] = useState(0);
    useResizeObserver(
        () => container.current,
        ({ contentRect }) => {
            if (contentRect.width > 0) setWidth(Math.floor(contentRect.width));
        },
        [],
        gantt && !source
    );
    const measuring = gantt && !width && typeof ResizeObserver !== "undefined";
    const layoutWidth = gantt ? Math.max(width, 34 * token.fontSize) : 0;
    const image = useRef<HTMLImageElement>(null);
    const [diagram, setDiagram] = useState<{ blob: Blob; url: string }>();
    const [failed, setFailed] = useState(false);
    const [ready, setReady] = useState(false);
    const highlight = resolveHighlightTheme("system", token);

    useEffect(() => {
        let cancelled = false;
        let url: string | undefined;
        setDiagram(undefined);
        setFailed(false);
        setReady(false);
        if (source || measuring || !code.trim()) return;
        renderDiagram(code, token, layoutWidth, () => cancelled)
            .then((blob) => {
                if (!blob || cancelled) return;
                url = URL.createObjectURL(blob);
                setDiagram({ blob, url });
            })
            .catch(() => {
                if (!cancelled) setFailed(true);
            });
        return () => {
            cancelled = true;
            // Allow the current image request to finish when a resize replaces it.
            if (url) window.setTimeout(URL.revokeObjectURL.bind(URL, url), 100);
        };
    }, [code, token, layoutWidth, measuring, source]);

    const toggle = source ? "Show diagram" : "Show source";
    return (
        <div
            ref={container}
            {...omit(["key"], others)}
            className={["dac-mermaid", others.className].filter(Boolean).join(" ")}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            data-theme={getVisualizationColorScheme(token)}
            aria-busy={!source && !!code.trim() && !failed && !ready}
            style={{
                background: token.colorBgContainer,
                color: token.colorText,
                fontFamily: token.fontFamily,
                whiteSpace: "normal",
                minWidth: 0,
                overflowX: "auto",
                ...others.style,
            }}
        >
            {showToolbar && (
                <div style={{ display: "flex", justifyContent: "flex-end", alignItems: "center", gap: 4, padding: 4 }}>
                    {failed && (
                        <span role="status" style={{ marginInlineEnd: "auto", color: token.colorTextSecondary }}>
                            Unable to render diagram
                        </span>
                    )}
                    <Button
                        size="small"
                        type="text"
                        title={toggle}
                        aria-label={toggle}
                        icon={
                            source ? (
                                <ApartmentOutlined />
                            ) : (
                                <span
                                    aria-hidden
                                    style={{ fontFamily: token.fontFamilyCode, fontWeight: token.fontWeightStrong }}
                                >
                                    {"</>"}
                                </span>
                            )
                        }
                        onClick={() => setProps({ view: source ? "diagram" : "source" })}
                    />
                    {diagram && ready && !source && !failed && (
                        <>
                            <Button
                                size="small"
                                type="text"
                                icon={<DownloadOutlined />}
                                title="Download SVG"
                                onClick={() => downloadBlob(diagram.blob, filename + ".svg")}
                            >
                                SVG
                            </Button>
                            <Button
                                size="small"
                                type="text"
                                icon={<DownloadOutlined />}
                                title="Download PNG"
                                onClick={() => image.current && downloadPng(image.current, filename)}
                            >
                                PNG
                            </Button>
                        </>
                    )}
                </div>
            )}
            {source || failed ? (
                <HighlightedCode
                    className="dac-highlight"
                    code={code}
                    language="mermaid"
                    style={{ ...getHighlightRootStyle(token, highlight.theme, true), display: "block" }}
                    theme={highlight.theme}
                />
            ) : (
                diagram && (
                    <img
                        ref={image}
                        key={diagram.url}
                        alt={ariaLabel || "Mermaid diagram"}
                        src={diagram.url}
                        style={{ display: "block", maxWidth: gantt ? "none" : "100%", height: "auto", margin: "auto" }}
                        onLoad={() => setReady(true)}
                        onError={() => setFailed(true)}
                    />
                )
            )}
        </div>
    );
};
export default Mermaid;
