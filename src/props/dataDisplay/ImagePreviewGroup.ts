import { ChildrenProps, SemanticDOMProps } from "props/shared/common";
import { DataDisplayBaseProps, JSONValue, OpenStateProps } from "./common";
import { ImageProps } from "./Image";

export interface ImagePreviewGroupProps extends DataDisplayBaseProps, ChildrenProps, OpenStateProps, SemanticDOMProps {
    /** Fallback image URL when an item fails to load */
    fallback?: string;
    /** Component item definitions. */
    items?: Array<string | Record<string, JSONValue>>;
    /** Enable preview or configure the preview dialog */
    preview?: ImageProps["preview"];
    /** Controlled current index. */
    current?: number;
}
