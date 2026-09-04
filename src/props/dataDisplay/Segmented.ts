import { SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface SegmentedProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Ant Design block configuration. */
    block?: boolean;
    /** Initial uncontrolled value. */
    defaultValue?: Key;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Native name shared by the generated radio inputs. */
    name?: string;
    /** Component option definitions. */
    options?: Array<Key | Record<string, JSONValue>>;
    /** Ant Design orientation configuration. */
    orientation?: "horizontal" | "vertical";
    /** Ant Design shape configuration. */
    shape?: "default" | "round";
    /** Component size. */
    size?: "small" | "medium" | "large";
    /** Controlled component value. */
    value?: Key;
    /** Ant Design vertical configuration. */
    vertical?: boolean;
}
