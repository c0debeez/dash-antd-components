import { DashNode, FunctionProps, SemanticDOMProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, JSONValue } from "./common";

export interface CollapseProps extends Omit<DataDisplayBaseProps, "children">, PersistenceProps, SemanticDOMProps {
    /** If true, Collapse renders as Accordion */
    accordion?: boolean;
    /** Key of the active panel */
    activeKey?: JSONValue;
    /** Initial uncontrolled active key. */
    defaultActiveKey?: JSONValue;
    /** Toggles rendering of the border around the collapse block */
    bordered?: boolean;
    /** Specify how to trigger Collapse. Either by clicking icon or by clicking any area in header or disable collapse functionality itself */
    collapsible?: "header" | "icon" | "disabled";
    /** Destroy Inactive Panel */
    destroyOnHidden?: boolean;
    /** Fixed expand icon or a named render function reference. */
    expandIcon?: DashNode | FunctionProps;
    /** Set expand icon placement */
    expandIconPlacement?: "start" | "end";
    /** Make the collapse borderless and its background transparent */
    ghost?: boolean;
    /** Component item definitions. */
    items?: Array<Record<string, JSONValue>>;
    /** Component size. */
    size?: "small" | "medium" | "large";
}
