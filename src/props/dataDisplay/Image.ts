import React from "react";
import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps } from "./common";

export interface ImageProps extends DataDisplayBaseProps, OpenStateProps, SemanticDOMProps {
    /** Ant Design alt configuration. */
    alt?: string;
    /** Ant Design fallback configuration. */
    fallback?: string;
    /** Ant Design height configuration. */
    height?: string | number;
    /** Ant Design placeholder content. */
    placeholder?: React.ReactNode;
    /** Ant Design preview configuration. */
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
              icons?: Record<string, DashNode>;
              /** Preview close icon. */
              closeIcon?: DashNode;
              /** Preview mask configuration or content. */
              mask?: boolean | Record<string, JSONValue> | DashNode;
              /** Named function used to render the image count. */
              countRender?: FunctionProps;
              /** Named function used to render the preview image. */
              imageRender?: FunctionProps;
              /** Named function used to render preview actions. */
              actionsRender?: FunctionProps;
          };
    /** Ant Design src configuration. */
    src?: string;
    /** Ant Design width configuration. */
    width?: string | number;
    /** Ant Design previewCurrent configuration. */
    previewCurrent?: number;
    /** Number of times the image loaded successfully. Read-only. */
    n_load?: number;
    /** Number of times the image failed to load. Read-only. */
    n_error?: number;
}
