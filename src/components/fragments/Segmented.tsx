import React, { useMemo } from "react";
import AntdSegmented from "antd/es/segmented";
import { SegmentedProps } from "props/dataDisplay";
import { normalizeItemSlots, resolveAntdProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Segmented */
const Segmented = (props: SegmentedProps) => {
    const { loading_state, n_changes, setProps, value } = props;
    const componentPath = getContextPath();
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const normalizedOptions = useMemo(
        () => normalizeItemSlots(resolved.options, ["label", "icon"], [...componentPath, "props", "options"]),
        [componentPath, resolved.options]
    );
    return (
        <AntdSegmented
            {...(resolved as unknown as React.ComponentProps<typeof AntdSegmented>)}
            options={normalizedOptions as React.ComponentProps<typeof AntdSegmented>["options"]}
            value={value}
            onChange={(nextValue) => setProps?.({ value: nextValue, n_changes: (n_changes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Segmented;
