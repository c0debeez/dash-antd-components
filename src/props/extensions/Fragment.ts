import { DashBaseProps } from "props/shared/dash";
import type { JSONValue } from "props/shared/compound";
import React from "react";

export interface FragmentProps extends DashBaseProps {
    /** Components returned without creating an additional DOM wrapper. */
    children?: React.ReactNode;
    /** Token names to expose to Dash. Unknown names are ignored. When omitted, all JSON-safe tokens are returned. */
    tokenKeys?: string[];
    /** Current Ant Design theme tokens inherited from the nearest ConfigProvider. Read-only. */
    token?: Record<string, JSONValue>;
    /** Current CSS-in-JS hash identifier inherited from the nearest ConfigProvider. Read-only. */
    hashId?: string;
    /** Current Ant Design locale name inherited from the nearest ConfigProvider. Read-only. */
    locale?: string;
    /** Current light or dark appearance inferred from the resolved Ant Design theme tokens. Read-only. */
    theme?: "light" | "dark";
}
