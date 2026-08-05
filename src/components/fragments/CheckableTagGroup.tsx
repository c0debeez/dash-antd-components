import React, { useMemo } from "react";
import AntdTag from "antd/es/tag";
import { CheckableTagGroupProps } from "props/dataDisplay";
import { normalizeItemSlots, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

const CheckableTagGroup = (props: CheckableTagGroupProps) => {
    const componentPath = getContextPath();
    const options = useMemo(
        () => normalizeItemSlots(props.options, ["label"], [...componentPath, "props", "options"]),
        [componentPath, props.options]
    );
    return (
        <AntdTag.CheckableTagGroup
            {...(resolveAntdProps(props as unknown as Record<string, unknown>) as React.ComponentProps<
                typeof AntdTag.CheckableTagGroup
            >)}
            options={options as React.ComponentProps<typeof AntdTag.CheckableTagGroup>["options"]}
            onChange={(value) => props.setProps?.({ value, n_changes: (props.n_changes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
        />
    );
};
export default CheckableTagGroup;
