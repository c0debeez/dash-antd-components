import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CollapseProps extends Omit<DataDisplayBaseProps, "children">, PersistenceProps, SemanticDOMProps {
    /** Ant Design accordion configuration. */
    accordion?: boolean;
    /** Ant Design activeKey configuration. */
    activeKey?: JSONValue;
    /** Initial uncontrolled active key. */
    defaultActiveKey?: JSONValue;
    /** Ant Design bordered configuration. */
    bordered?: boolean;
    /** Ant Design collapsible configuration. */
    collapsible?: "header" | "icon" | "disabled";
    /** Ant Design destroyOnHidden configuration. */
    destroyOnHidden?: boolean;
    /** Fixed expand icon or a named render function reference. */
    expandIcon?: DashNode | FunctionProps;
    /** Ant Design expandIconPlacement configuration. */
    expandIconPlacement?: "start" | "end";
    /** Ant Design ghost configuration. */
    ghost?: boolean;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Component size. */
    size?: "small" | "medium" | "large";
}
