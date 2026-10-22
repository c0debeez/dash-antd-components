import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface QRCodeProps extends DataDisplayBaseProps, SemanticDOMProps {
    /** Render QR modules with boosted error correction when possible. */
    boostLevel?: boolean;
    /** QRCode Background Color */
    bgColor?: string;
    /** Whether has border style */
    bordered?: boolean;
    /** QRCode Color */
    color?: string;
    /** Error Code Level */
    errorLevel?: "L" | "M" | "Q" | "H";
    /** Icon content. */
    icon?: string;
    /** include image size */
    iconSize?: number | { width: number; height: number };
    /** Settings for the image placed in the QR code center */
    imageSettings?: Record<string, JSONValue>;
    /** Quiet zone size (in modules). 0 means no margin */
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
