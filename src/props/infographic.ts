import { DashBaseProps } from "props/dash";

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

export interface InfographicProps extends DashBaseProps {
    /**
     * AntV Infographic syntax string or JSON-safe render options.
     */
    options: string | Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /**
     * JSON-safe renderer configuration. The wrapper owns container; width and height default to 100%, and theme follows ConfigProvider.
     */
    config?: InfographicConfig;
    /** Number of rendered lifecycle notifications. Read-only. */
    n_rendered?: number;
    /** Number of loaded lifecycle notifications. Read-only. */
    n_loaded?: number;
    /** Number of warning lifecycle notifications. Read-only. */
    n_warning?: number;
    /** Number of error lifecycle notifications. Read-only. */
    n_error?: number;
    /** JSON-safe payload from the latest warning. Read-only. */
    warningData?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** JSON-safe payload from the latest error. Read-only. */
    errorData?: any; // eslint-disable-line @typescript-eslint/no-explicit-any
}
