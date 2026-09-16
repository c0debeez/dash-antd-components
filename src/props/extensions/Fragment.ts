import { DashBaseProps } from "props/shared/dash";
import React from "react";

export interface FragmentProps extends DashBaseProps {
    /** Components returned without creating an additional DOM wrapper. */
    children?: React.ReactNode;
    /** Current Ant Design theme tokens inherited from the nearest ConfigProvider. Read-only. */
    token?: Record<string, any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    /** Current Ant Design locale name inherited from the nearest ConfigProvider. Read-only. */
    locale?: string;
    /** Current light or dark appearance inferred from the resolved Ant Design theme tokens. Read-only. */
    theme?: "light" | "dark";
}
