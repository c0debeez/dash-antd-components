import React from "react";
import AntdCascader from "antd/es/cascader";
import { CascaderPanelProps } from "props/compound";
import { resolveAntdProps, sanitizeForDash } from "utils/antd";
/** Cascader.Panel */
const CascaderPanel = (props: CascaderPanelProps) => (
    <AntdCascader.Panel
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
            typeof AntdCascader.Panel
        >)}
        onChange={(value, selectedOptions) =>
            props.setProps?.({
                value,
                selectedOptions: sanitizeForDash(selectedOptions),
                n_changes: (props.n_changes || 0) + 1,
            })
        }
    />
);
export default CascaderPanel;
