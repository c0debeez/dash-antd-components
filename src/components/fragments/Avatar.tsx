import React from "react";
import AntdAvatar from "antd/es/avatar";
import { AvatarProps } from "props/dataDisplay";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Avatar */
const Avatar = (props: AvatarProps) => {
    const { children, icon, loading_state, n_clicks, n_errors, setProps, src } = props;
    const Component = AntdAvatar as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...cleanAntdProps(props as unknown as Record<string, unknown>)}
            src={renderDashSlot(src)}
            icon={renderDashSlot(icon)}
            onClick={() => setProps?.({ n_clicks: (n_clicks || 0) + 1 })}
            onError={() => {
                setProps?.({ n_errors: (n_errors || 0) + 1 });
                return false;
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Avatar;
