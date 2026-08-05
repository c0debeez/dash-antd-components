import React from "react";
import AntdTag from "antd/es/tag";
import { CheckableTagProps } from "props/dataDisplay";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const CheckableTag = (props: CheckableTagProps) => (
    <AntdTag.CheckableTag
        {...(resolveAntdProps(props as unknown as Record<string, unknown>) as unknown as React.ComponentProps<
            typeof AntdTag.CheckableTag
        >)}
        checked={props.checked || false}
        onChange={(checked) => props.setProps?.({ checked, n_changes: (props.n_changes || 0) + 1 })}
        data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
    >
        {renderDashSlot(props.children)}
    </AntdTag.CheckableTag>
);
export default CheckableTag;
