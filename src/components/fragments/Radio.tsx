import React from "react";
import AntdRadio from "antd/es/radio";
import { RadioProps } from "props/dataEntry/Radio";
import { renderDashSlot, resolveAntdProps, useAntdDashEventProps } from "utils/antd";
import { getContextPath, getLoadingState } from "utils/dash3";

/** Radio */
const Radio = (props: RadioProps) => {
    const { children, loading_state } = props;
    const componentPath = getContextPath();
    const radioProps = resolveAntdProps(props as unknown as Record<string, unknown>, componentPath);
    ["block", "buttonStyle", "defaultValue", "options", "optionType", "radioValue", "size"].forEach(
        (name) => delete radioProps[name]
    );

    return (
        <AntdRadio
            {...radioProps}
            {...useAntdDashEventProps({ ...(props as unknown as Record<string, unknown>), checked: props.checked })}
            onBlur={() => props.setProps?.({ n_blur: (props.n_blur ?? 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </AntdRadio>
    );
};

export default Radio;
