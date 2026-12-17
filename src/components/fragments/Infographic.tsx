import "./Infographic.css";
import { Infographic as AntVInfographic } from "@antv/infographic";
import { theme as antdTheme } from "antd";
import merge from "lodash/merge";
import React, { useEffect, useMemo, useRef, useState } from "react";
import type { InfographicProps } from "props/extensions/Infographic";
import { downloadRemoteDataUrl } from "utils/browserDownload";
import { getLoadingState } from "utils/dash3";
import { useDeepCompareSignal } from "utils/useDeepCompareSignal";
import { useResizeObserver } from "utils/useResizeObserver";
import { getVisualizationColorScheme } from "utils/visualizationTheme";
import ImageExportButton from "./ImageExportButton";

const RESERVED_CONFIG = new Set(["container", "plugins", "interactions", "elements"]);

const cleanConfig = (config: InfographicProps["config"] = {}) =>
    Object.fromEntries(Object.entries(config).filter(([name]) => !RESERVED_CONFIG.has(name)));

const cleanOptions = (options: InfographicProps["options"]): InfographicProps["options"] => {
    if (typeof options === "string") return options;
    return Object.fromEntries(Object.entries(options).filter(([name]) => name !== "container"));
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
        options: optionsProp,
        config: configProp,
        export: imageExport,
        loading_state,
        ...otherProps
    } = props;
    const config = configProp ?? {};
    const options = optionsProp ?? "";

    const rootRef = useRef<HTMLDivElement>(null);
    const infographicRef = useRef<AntVInfographic | null>(null);
    const optionsRef = useRef(options);
    const renderRef = useRef<((resize?: boolean) => void) | null>(null);
    const [exporting, setExporting] = useState(false);
    const defaultTheme = getVisualizationColorScheme(token);
    const configSignal = useDeepCompareSignal({
        config,
        defaultTheme,
        fontFamily: token.fontFamily,
        colorBg: token.colorBgContainer,
    });
    const optionsSignal = useDeepCompareSignal(options);

    const revisionRef = useRef(optionsSignal);
    revisionRef.current = optionsSignal;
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

        let width = 0;
        let height = 0;
        let revision = -1;
        let timer: ReturnType<typeof setTimeout> | undefined;

        const render = (resize = false) => {
            clearTimeout(timer);
            if (resize) {
                timer = setTimeout(render, 75);
                return;
            }
            const nextWidth = container.clientWidth;
            const nextHeight = container.clientHeight;
            if (!nextWidth || !nextHeight) return;
            if (width === nextWidth && height === nextHeight && revision === revisionRef.current) return;

            try {
                const infographic = (infographicRef.current ??= new AntVInfographic(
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
                ));
                infographic.render(cleanOptions(optionsRef.current));
                width = nextWidth;
                height = nextHeight;
                revision = revisionRef.current;
            } catch (error) {
                revision = -1;
                infographicRef.current?.destroy();
                infographicRef.current = null;
                console.error("Failed to render Infographic", error);
            }
        };
        renderRef.current = render;
        return () => {
            clearTimeout(timer);
            renderRef.current = null;
            infographicRef.current?.destroy();
            infographicRef.current = null;
        };
        // configSignal covers the constructor settings; options are read on demand.
    }, [configSignal]); // eslint-disable-line react-hooks/exhaustive-deps

    useEffect(() => {
        renderRef.current?.();
    }, [configSignal, optionsSignal]);

    useResizeObserver(
        () => rootRef.current,
        () => renderRef.current?.(true),
        [configSignal]
    );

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
            await downloadRemoteDataUrl(data, `${filename}.${format}`);
        })()
            .catch((error: unknown) => {
                console.error("Failed to export Infographic image", error);
            })
            .finally(() => {
                setExporting(false);
            });
    };

    return (
        <div
            {...forwardedAttributes}
            id={id}
            className={["dac-infographic", className].filter(Boolean).join(" ")}
            style={style}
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
