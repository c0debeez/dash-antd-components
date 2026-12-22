import React from "react";
import { ChildrenProps } from "props/shared/common";
import { PersistenceProps } from "props/shared/dash";
import { DataDisplayBaseProps, Key } from "./common";

export interface CheckableTagProps extends DataDisplayBaseProps, ChildrenProps, PersistenceProps {
    /** Checked status of Tag */
    checked?: boolean;
    /** Whether the component is disabled. */
    disabled?: boolean;
    /** Icon content. */
    icon?: React.ReactNode;
    /** Controlled component value. */
    value?: Key;
}
