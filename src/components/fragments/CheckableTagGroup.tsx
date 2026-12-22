import React, { useMemo } from "react";
import AntdTag from "antd/es/tag";
import { CheckableTagGroupProps } from "props/dataDisplay/CheckableTagGroup";
import { normalizeItemSlots, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

const CheckableTagGroup = (props: CheckableTagGroupProps) => {
    const componentPath = getContextPath();
    const options = useMemo(
        () => normalizeItemSlots(props.options, ["label"], [...componentPath, "props", "options"]),
        [componentPath, props.options]
    );
    const Group = AntdTag.CheckableTagGroup as React.ComponentType<Record<string, unknown>>;
    return (
        <Group
            {...resolveAntdProps(props as unknown as Record<string, unknown>, componentPath)}
            options={options}
            onChange={(value: unknown) => props.setProps?.({ value })}
            data-dash-is-loading={getLoadingState(props.loading_state) || undefined}
        />
    );
};
export default CheckableTagGroup;
