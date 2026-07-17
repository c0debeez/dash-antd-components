import React from "react";
import AntdMentions from "antd/es/mentions";
import { MentionsProps } from "props/antd";
import { cleanAntdProps, useAntdDashEventProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Mentions */
const Mentions = (props: MentionsProps) => {
    const { children, loading_state } = props;
    const Component = AntdMentions as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            {...useAntdDashEventProps(props as unknown as Record<string, unknown>)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {children}
        </Component>
    );
};

export default Mentions;
