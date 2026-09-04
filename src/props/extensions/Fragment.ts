import { DashBaseProps } from "props/shared/dash";
import React from "react";

export interface FragmentProps extends DashBaseProps {
    /** Components returned without creating an additional DOM wrapper. */
    children?: React.ReactNode;
    /** Current Ant Design theme tokens inherited from the nearest ConfigProvider. Read-only. */
    token?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
}
