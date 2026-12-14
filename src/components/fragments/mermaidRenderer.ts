import type { GlobalToken } from "antd";
import mermaid, { type MermaidConfig } from "mermaid";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import { downloadBlob } from "utils/browserDownload";

let sequence = 0;
let queue = Promise.resolve();

// The base theme derives flowchart nodes, actors and classes from the primary palette.
function diagramConfig(token: GlobalToken): MermaidConfig {
    const { fontFamily, fontSize, colorText, colorBgContainer } = token;
    return {
        startOnLoad: false,
        securityLevel: "strict",
        suppressErrorRendering: true,
        theme: "base",
        fontFamily,
        htmlLabels: false,
        flowchart: { htmlLabels: false },
        themeVariables: {
            darkMode: getVisualizationColorScheme(token) === "dark",
            fontFamily,
            fontSize: fontSize + "px",
            background: colorBgContainer,
            primaryColor: token.colorPrimaryBg,
            primaryBorderColor: token.colorPrimaryBorderHover,
            primaryTextColor: colorText,
            secondaryColor: token.colorPrimaryBgHover,
            secondaryBorderColor: token.colorPrimaryBorder,
            secondaryTextColor: colorText,
            tertiaryColor: token.colorFillQuaternary,
            tertiaryBorderColor: token.colorBorder,
            tertiaryTextColor: colorText,
            lineColor: token.colorTextSecondary,
            arrowheadColor: token.colorTextSecondary,
            edgeLabelBackground: colorBgContainer,
            dropShadow: "none",
            noteBkgColor: token.colorWarningBg,
            noteBorderColor: token.colorWarningBorder,
            noteTextColor: colorText,
            signalColor: token.colorTextSecondary,
            actorLineColor: token.colorBorder,
            gridColor: token.colorBorderSecondary,
            sectionBkgColor: token.colorFillTertiary,
            sectionBkgColor2: token.colorFillQuaternary,
            altSectionBkgColor: colorBgContainer,
            activeTaskBkgColor: token.colorPrimaryBgHover,
            activeTaskBorderColor: token.colorPrimary,
            doneTaskBkgColor: token.colorSuccessBg,
            doneTaskBorderColor: token.colorSuccessBorder,
            critBkgColor: token.colorErrorBg,
            critBorderColor: token.colorErrorBorder,
            todayLineColor: token.colorError,
            taskTextClickableColor: token.colorLink,
        },
        sequence: {
            actorFontFamily: fontFamily,
            actorFontSize: fontSize,
            messageFontFamily: fontFamily,
            messageFontSize: fontSize,
            noteFontFamily: fontFamily,
            noteFontSize: fontSize,
        },
        gantt: {
            fontSize,
            sectionFontSize: fontSize,
            barHeight: token.controlHeight,
            barGap: token.marginXS,
            leftPadding: 7 * fontSize,
            rightPadding: 2 * fontSize,
        },
        themeCSS: `.grid .tick text {font-size: ${token.fontSizeSM}px;stroke:none;} .grid .tick line {stroke:${token.colorBorder};}`,
    };
}

export function renderDiagram(code: string, token: GlobalToken, layoutWidth: number, cancelled: () => boolean) {
    // Mermaid configuration is global. Keep initialization and rendering atomic across providers.
    const job = queue.then(async () => {
        if (cancelled()) return;
        mermaid.initialize(diagramConfig(token));
        const host = document.createElement("div");
        host.style.cssText = "position:fixed;left:-100000px;top:0;visibility:hidden;pointer-events:none";
        // Gantt measures its SVG parent rather than computing a natural graph width.
        if (layoutWidth) host.style.width = layoutWidth + "px";
        document.body.appendChild(host);
        try {
            const { svg } = await mermaid.render("dac-mermaid-" + ++sequence, code, host);
            const root = new DOMParser().parseFromString(svg, "image/svg+xml").documentElement;
            if (!(root instanceof SVGSVGElement)) throw new Error("Invalid diagram SVG");
            const { width, height } = root.viewBox.baseVal;
            if (!(width > 0 && height > 0)) throw new Error("Invalid diagram size");
            root.setAttribute("width", String(Math.ceil(width)));
            root.setAttribute("height", String(Math.ceil(height)));
            root.style.removeProperty("max-width");
            root.style.backgroundColor = token.colorBgContainer;
            return new Blob([new XMLSerializer().serializeToString(root)], { type: "image/svg+xml" });
        } finally {
            host.remove();
        }
    });
    queue = job.then(
        () => undefined,
        () => undefined
    );
    return job;
}

export function downloadPng(image: HTMLImageElement, filename: string) {
    const { naturalWidth: width, naturalHeight: height } = image;
    const scale = Math.min(2, 8192 / width, 8192 / height, Math.sqrt(16000000 / (width * height)));
    const canvas = document.createElement("canvas");
    canvas.width = Math.max(1, Math.round(width * scale));
    canvas.height = Math.max(1, Math.round(height * scale));
    const ctx = canvas.getContext("2d");
    if (!ctx) throw new Error("Canvas unavailable");
    ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
    canvas.toBlob((blob) => {
        if (blob) downloadBlob(blob, filename + ".png");
    });
}
