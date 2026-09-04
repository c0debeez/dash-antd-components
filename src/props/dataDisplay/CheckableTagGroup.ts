import { SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue, Key } from "./common";

export interface CheckableTagGroupProps extends DataDisplayBaseProps, PersistenceProps, SemanticDOMProps {
    /** Initial uncontrolled value. */
    defaultValue?: Key | Key[] | null;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Ant Design multiple configuration. */
    multiple?: boolean;
    /** Component option definitions. */
    options?: Array<Key | Record<string, JSONValue>>;
    /** Controlled component value. */
    value?: Key | Key[] | null;
}
