import React from "react";
import AntdTypography from "antd/es/typography";
import { TypographyProps } from "props/antd";
import { cleanAntdProps, getAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Typography */
const Typography = (props: TypographyProps) => {
    const { children, loading_state } = props;
    const Component = AntdTypography as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            {...getAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Typography;
