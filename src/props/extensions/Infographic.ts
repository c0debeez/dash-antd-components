import { DashBaseProps } from "props/shared/dash";

export interface InfographicConfig {
    /** Width passed to the Infographic renderer. Defaults to 100%. */
    width?: number | string;
    /** Height passed to the Infographic renderer. Defaults to 100%. */
    height?: number | string;
    /** Inner padding of the infographic canvas. */
    padding?: number | number[];
    /** Built-in template name. */
    template?: string;
    /** Built-in theme name. When omitted, light or dark follows ConfigProvider. */
    theme?: string;
    /** JSON-safe design overrides. */
    design?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe theme overrides. */
    themeConfig?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Attributes and styles applied to the generated SVG root. */
    svg?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Whether the built-in infographic editor is enabled. Defaults to false. */
    editable?: boolean;
}

export interface InfographicImageExportConfig {
    /** Accessible label and tooltip for the download button. Defaults according to the ConfigProvider locale. */
    label?: string;
    /** Export format. Defaults to png. */
    format?: "png" | "svg";
    /** Pixel ratio used for PNG export. Defaults to 1. */
    pixelRatio?: number;
    /** Download filename without its extension. Defaults to infographic_export. */
    filename?: string;
}

export interface InfographicExportRequest extends InfographicImageExportConfig {
    /** Unique command identifier. Change it to request another download. */
    requestId: string | number;
}

export interface InfographicProps extends DashBaseProps {
    /**
     * AntV Infographic syntax string or JSON-safe render options.
     */
    options: string | Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * JSON-safe renderer configuration. The wrapper owns container; width and height default to 100%, and theme follows ConfigProvider.
     */
    config?: InfographicConfig;
    /** Show a built-in image download button. True uses localized PNG defaults; an object configures label, format, filename, and pixelRatio. */
    export?: boolean | InfographicImageExportConfig;
    /** Download an image without showing the built-in button. Change requestId for each export. Options override export settings. */
    exportRequest?: InfographicExportRequest;
}
