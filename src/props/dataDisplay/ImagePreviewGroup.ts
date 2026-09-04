import { SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps } from "./common";
import { ImageProps } from "./Image";

export interface ImagePreviewGroupProps extends DataDisplayBaseProps, OpenStateProps, SemanticDOMProps {
    /** Ant Design fallback configuration. */
    fallback?: string;
    /** Component item definitions. */
    items?: Array<string | Record<string, JSONValue>>;
    /** Ant Design preview configuration. */
    preview?: ImageProps["preview"];
    /** Controlled current index. */
    current?: number;
}
