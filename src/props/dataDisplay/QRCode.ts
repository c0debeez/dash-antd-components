import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface QRCodeProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Render QR modules with boosted error correction when possible. */
    boostLevel?: boolean;
    /** Ant Design bgColor configuration. */
    bgColor?: string;
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design color configuration. */
    color?: string;
    /** Ant Design errorLevel configuration. */
    errorLevel?: "L" | "M" | "Q" | "H";
    /** Icon content. */
    icon?: string;
    /** Ant Design iconSize configuration. */
    iconSize?: number | { width: number; height: number };
    /** Ant Design imageSettings configuration. */
    imageSettings?: Record<string, JSONValue>;
    /** Ant Design marginSize configuration. */
    marginSize?: number;
    /** Component size. */
    size?: number;
    /** Component status. */
    status?: "active" | "expired" | "loading" | "scanned";
    /** Fixed status content or a named render function reference. */
    statusRender?: DashNode | FunctionProps;
    /** Component type. */
    type?: "canvas" | "svg";
    /** Controlled component value. */
    value: string | string[];
    /** Number of times an expired QR code requested a refresh. Read-only. */
    n_refresh?: number;
}
