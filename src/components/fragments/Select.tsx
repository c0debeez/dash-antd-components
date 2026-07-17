import React, { useMemo } from "react";
import AntdSelect from "antd/es/select";
import { SelectProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps, normalizeOptions, withDefaultConfigProvider } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Select */
const Select = (props: SelectProps) => {
    const { children, loading_state, options } = props;
    const Component = AntdSelect as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const normalizedOptions = useMemo(() => normalizeOptions(options), [options]);

    return withDefaultConfigProvider(
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            optionLabelProp={(props as unknown as { optionLabelProp?: string }).optionLabelProp || "label"}
            options={normalizedOptions}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>,
        props as unknown as Parameters<typeof withDefaultConfigProvider>[1]
    );
};

export default Select;
