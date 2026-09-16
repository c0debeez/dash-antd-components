import { Infographic as AntVInfographic } from "@antv/infographic";
import { theme as antdTheme } from "antd";
import isEqual from "lodash/isEqual";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { InfographicProps } from "props/extensions/Infographic";
import { getLoadingState } from "utils/dash3";
import { isDarkColor } from "utils/theme";
import ImageExportButton from "./ImageExportButton";

const RESERVED_CONFIG = new Set(["container", "plugins", "interactions", "elements"]);

const useDeepCompareSignal = (value: unknown) => {
    const previous = useRef(value);
    const revision = useRef(0);
    if (!isEqual(previous.current, value)) {
        previous.current = value;
        revision.current += 1;
    }
    return revision.current;
};

const cleanConfig = (config: InfographicProps["config"] = {}) =>
    Object.fromEntries(Object.entries(config).filter(([name]) => !RESERVED_CONFIG.has(name)));

const cleanOptions = (options: InfographicProps["options"]): InfographicProps["options"] => {
    if (typeof options === "string") return options;
    return Object.fromEntries(Object.entries(options).filter(([name]) => name !== "container"));
};

const downloadDataURL = async (dataURL: string, fileName: string, type: "png" | "svg") => {
    const response = await fetch(dataURL);
    const blobURL = URL.createObjectURL(await response.blob());
    const link = document.createElement("a");
    link.style.display = "none";
    link.href = blobURL;
    link.download = `${fileName}.${type}`;
    document.body.appendChild(link);
    link.click();
    window.setTimeout(() => {
        link.remove();
        URL.revokeObjectURL(blobURL);
    }, 100);
};

/** Runtime adapter for @antv/infographic. */
const Infographic = (props: InfographicProps) => {
    const { token } = antdTheme.useToken();
    const {
        id,
        className,
        style,
        tabIndex,
        role,
        dir,
        lang,
        hidden,
        options = "",
        config = {},
        export: imageExport,
        loading_state,
        ...otherProps
    } = props;

    const rootRef = useRef<HTMLDivElement>(null);
    const infographicRef = useRef<AntVInfographic | null>(null);
    const optionsRef = useRef(options);
    const appliedOptionsRef = useRef<InfographicProps["options"] | null>(null);
    const [exporting, setExporting] = useState(false);
    const defaultTheme = isDarkColor(token.colorBgBase) ? "dark" : "light";
    const configSignal = useDeepCompareSignal({
        config,
        defaultTheme,
        fontFamily: token.fontFamily,
        colorBg: token.colorBgContainer,
    });
    const optionsSignal = useDeepCompareSignal(options);

    optionsRef.current = options;

    const forwardedAttributes = useMemo(
        () =>
            Object.fromEntries(
                Object.entries(otherProps).filter(
                    ([name, value]) => (name.startsWith("data-") || name.startsWith("aria-")) && value != null
                )
            ),
        [otherProps]
    );

    useEffect(() => {
        const container = rootRef.current;
        if (!container) return undefined;

        const infographic = new AntVInfographic(
            merge(
                {
                    container,
                    width: "100%",
                    height: "100%",
                    theme: defaultTheme,
                    themeConfig: {
                        colorBg: token.colorBgContainer,
                        base: { text: { "font-family": token.fontFamily } },
                    },
                },
                cleanConfig(config)
            )
        );
        infographicRef.current = infographic;

        const initialOptions = cleanOptions(optionsRef.current);
        infographic.render(initialOptions);
        appliedOptionsRef.current = optionsRef.current;

        return () => {
            infographic.destroy();
            if (infographicRef.current === infographic) infographicRef.current = null;
        };
        // configSignal intentionally recreates the Infographic instance.
    }, [configSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        const infographic = infographicRef.current;
        if (!infographic || isEqual(appliedOptionsRef.current, optionsRef.current)) return;
        infographic.render(cleanOptions(optionsRef.current));
        appliedOptionsRef.current = optionsRef.current;
        // optionsSignal intentionally represents a deep comparison of options.
    }, [optionsSignal]);

    useEffect(() => {
        const container = rootRef.current;
        if (!container || typeof ResizeObserver === "undefined") return undefined;

        let animationFrame: number | null = null;
        let previousWidth = container.clientWidth;
        let previousHeight = container.clientHeight;
        const observer = new ResizeObserver(([entry]) => {
            const width = Math.round(entry.contentRect.width);
            const height = Math.round(entry.contentRect.height);
            if (!width || !height || (width === previousWidth && height === previousHeight)) return;

            previousWidth = width;
            previousHeight = height;
            if (animationFrame !== null) window.cancelAnimationFrame(animationFrame);
            animationFrame = window.requestAnimationFrame(() => {
                animationFrame = null;
                infographicRef.current?.render(cleanOptions(optionsRef.current));
            });
        });
        observer.observe(container);

        return () => {
            observer.disconnect();
            if (animationFrame !== null) window.cancelAnimationFrame(animationFrame);
        };
    }, [configSignal]);

    const exportImage = () => {
        const infographic = infographicRef.current;
        if (!infographic || !imageExport || exporting) return;
        const config = imageExport === true ? {} : imageExport;
        const { format = "png", pixelRatio = 1, filename = "infographic_export" } = config;
        setExporting(true);

        void (async () => {
            const data =
                format === "png"
                    ? await infographic.toDataURL({ type: "png", dpr: Math.max(0.1, pixelRatio) })
                    : await infographic.toDataURL({ type: "svg" });
            await downloadDataURL(data, filename, format);
        })()
            .catch((error: unknown) => {
                console.error("Failed to export Infographic image", error);
            })
            .finally(() => {
                setExporting(false);
            });
    };

    const explicitHeight = style?.height ?? 450;
    const rootStyle = { width: "100%", height: explicitHeight, ...style } as React.CSSProperties;

    return (
        <div
            {...forwardedAttributes}
            id={id}
            className={className}
            style={rootStyle}
            tabIndex={tabIndex}
            role={role}
            dir={dir}
            lang={lang}
            hidden={hidden}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            <div style={{ position: "relative", isolation: "isolate", width: "100%", height: "100%" }}>
                <div ref={rootRef} style={{ width: "100%", height: "100%" }} />
                {imageExport ? (
                    <ImageExportButton
                        label={imageExport === true ? undefined : imageExport.label}
                        loading={exporting}
                        onClick={exportImage}
                    />
                ) : null}
            </div>
        </div>
    );
};

export default Infographic;
