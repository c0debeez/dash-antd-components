import { AutoFocusProps, ChildrenProps, DisabledProps, SemanticDOMProps } from "props/shared/common";
import { AntdComponentProps, ControlledValueProps } from "props/shared/antd";

export interface RadioProps
    extends AntdComponentProps, ChildrenProps, ControlledValueProps, DisabledProps, AutoFocusProps, SemanticDOMProps {
    /** Whether the radio is checked. */
    checked?: boolean;
    /** Initial uncontrolled checked state. */
    defaultChecked?: boolean;
    /** Native name shared by radio inputs in the group. */
    name?: string;
    /** Number of blur events. */
    n_blur?: number;
}
