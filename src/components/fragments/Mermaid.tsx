import { theme } from "antd";
import React, { useEffect, useRef, useState } from "react";
import type { MermaidProps } from "props/extensions/Mermaid";
import { getLoadingState } from "utils/dash3";
import { getHighlightRootStyle, HighlightedCode, resolveHighlightTheme } from "utils/highlight";
import { omit } from "utils/object";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { renderDiagram } from "./mermaidRenderer";
import "./Highlight.css";

const Mermaid = ({ code = "", ariaLabel, loading_state, ...others }: Omit<MermaidProps, "setProps">) => {
    const { token } = theme.useToken();

    const container = useRef<HTMLDivElement>(null);
    const gantt = /^\s*gantt\s*$/im.test(code);
    const [width, setWidth] = useState(0);
    useResizeObserver(
        () => container.current,
        ({ contentRect }) => {
            if (contentRect.width > 0) setWidth(Math.floor(contentRect.width));
        },
        [],
        gantt
    );
    const measuring = gantt && !width && typeof ResizeObserver !== "undefined";
    const layoutWidth = gantt ? Math.max(width, 34 * token.fontSize) : 0;
    const [diagram, setDiagram] = useState<string>();
    const [failed, setFailed] = useState(false);
    const [ready, setReady] = useState(false);
    const highlight = resolveHighlightTheme("system", token);

    useEffect(() => {
        let cancelled = false;
        let url: string | undefined;
        setDiagram(undefined);
        setFailed(false);
        setReady(false);
        if (measuring || !code.trim()) return;
        renderDiagram(code, token, layoutWidth, () => cancelled)
            .then((blob) => {
                if (!blob || cancelled) return;
                url = URL.createObjectURL(blob);
                setDiagram(url);
            })
            .catch(() => {
                if (!cancelled) setFailed(true);
            });
        return () => {
            cancelled = true;
            // Allow the current image request to finish when a resize replaces it.
            if (url) window.setTimeout(URL.revokeObjectURL.bind(URL, url), 100);
        };
    }, [code, token, layoutWidth, measuring]);

    return (
        <div
            ref={container}
            {...omit(["key"], others)}
            className={["dac-mermaid", others.className].filter(Boolean).join(" ")}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
            data-theme={getVisualizationColorScheme(token)}
            aria-busy={!!code.trim() && !failed && !ready}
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
            {failed ? (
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
                        key={diagram}
                        alt={ariaLabel || "Mermaid diagram"}
                        src={diagram}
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
