import React from "react";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, Key } from "./common";

export interface CheckableTagProps extends DataDisplayBaseProps, PersistenceProps {
    /** Ant Design checked configuration. */
    checked?: boolean;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Controlled component value. */
    value?: Key;
}
