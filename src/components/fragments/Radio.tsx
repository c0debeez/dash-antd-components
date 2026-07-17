import React from "react";
import AntdRadio from "antd/es/radio";
import { RadioProps } from "props/antd";
import { cleanAntdProps, normalizeOptions, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Radio */
const Radio = (props: RadioProps) => {
    const { children, loading_state, options, radioValue, ...antdProps } = props;
    const Component = (options === undefined ? AntdRadio : AntdRadio.Group) as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(antdProps as unknown as Record<string, unknown>)}
            {...(options === undefined ? { value: radioValue } : { options: normalizeOptions(options) })}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Radio;
