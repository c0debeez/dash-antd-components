import React, { useMemo } from "react";
import AntdSegmented from "antd/es/segmented";
import { SegmentedProps } from "props/dataDisplay";
import { cleanAntdProps, normalizeItemSlots } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Segmented */
const Segmented = (props: SegmentedProps) => {
    const { loading_state, n_changes, options, setProps, value } = props;
    const componentPath = getContextPath();
    const normalizedOptions = useMemo(
        () => normalizeItemSlots(options, ["label", "icon"], [...componentPath, "props", "options"]),
        [componentPath, options]
    );
    return (
        <AntdSegmented
            {...(cleanAntdProps(props as unknown as Record<string, unknown>) as unknown as React.ComponentProps<
                typeof AntdSegmented
            >)}
            options={normalizedOptions as React.ComponentProps<typeof AntdSegmented>["options"]}
            value={value}
            onChange={(nextValue) => setProps?.({ value: nextValue, n_changes: (n_changes || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        />
    );
};

export default Segmented;
