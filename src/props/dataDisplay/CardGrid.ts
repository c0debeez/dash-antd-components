import { ChildrenProps } from "props/shared/common";
import { DataDisplayBaseProps } from "./common";

export interface CardGridProps extends DataDisplayBaseProps, ChildrenProps {
    /** Lift up when hovering card grid */
    hoverable?: boolean;
}
