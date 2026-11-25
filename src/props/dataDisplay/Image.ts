import React from "react";
import { FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps } from "./common";

export interface ImageProps extends DataDisplayBaseProps, OpenStateProps, SemanticDOMProps {
    /** Image description */
    alt?: string;
    /** Fallback URL when load fails */
    fallback?: string;
    /** Image height */
    height?: string | number;
    /** Ant Design placeholder content. */
    placeholder?: React.ReactNode;
    /** Preview configuration; set to false to disable */
    preview?:
        | boolean
        | {
              /** Alternative source used by the preview. */
              src?: string;
              /** Alternative text used by the preview image. */
              alt?: string;
              /** Scale increment used by zoom controls. */
              scaleStep?: number;
              /** Minimum preview scale. */
              minScale?: number;
              /** Maximum preview scale. */
              maxScale?: number;
              /** Whether mouse-wheel zoom is enabled. Default: true */
              wheel?: boolean;
              /** Whether the preview is open. Prefer the top-level open Dash prop for callbacks. */
              open?: boolean;
              /** Named function or selector used to resolve the preview portal container. */
              getContainer?: FunctionProps | string | false;
              /** Preview z-index. */
              zIndex?: number;
              /** Whether focus is trapped inside the preview. Default: true */
              focusTrap?: boolean;
              /** Whether the preview image can be dragged. */
              movable?: boolean;
              /** Preview operation icons. */
              icons?: Record<string, React.ReactNode>;
              /** Preview close icon. */
              closeIcon?: React.ReactNode;
              /** Preview mask configuration or content. */
              mask?: boolean | Record<string, JSONValue> | React.ReactNode;
              /** Named function used to render the image count. */
              countRender?: FunctionProps;
              /** Named function used to render the preview image. */
              imageRender?: FunctionProps;
              /** Named function used to render preview actions. */
              actionsRender?: FunctionProps;
          };
    /** Image URL */
    src?: string;
    /** Image width */
    width?: string | number;
    /** Current preview index reported to Dash */
    previewCurrent?: number;
    /** Number of times the image loaded successfully. Read-only. */
    n_load?: number;
    /** Number of times the image failed to load. Read-only. */
    n_error?: number;
}
