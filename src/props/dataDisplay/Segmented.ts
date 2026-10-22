import { SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface SegmentedProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Option to fit width to its parent\'s width */
    block?: boolean;
    /** Initial uncontrolled value. */
    defaultValue?: Key;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Native name shared by the generated radio inputs. */
    name?: string;
    /** Component option definitions. */
    options?: Array<Key | Record<string, JSONValue>>;
    /** Orientation */
    orientation?: "horizontal" | "vertical";
    /** shape of Segmented */
    shape?: "default" | "round";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Controlled component value. */
    value?: Key;
    /** Orientation. Simultaneously existing with orientation, orientation takes priority */
    vertical?: boolean;
}
