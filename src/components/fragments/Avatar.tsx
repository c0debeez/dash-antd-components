import React from "react";
import AntdAvatar from "antd/es/avatar";
import { AvatarProps } from "props/dataDisplay/Avatar";
import { cleanAntdProps, renderDashSlot } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Avatar */
const Avatar = (props: AvatarProps) => {
    const { children, icon, loading_state, n_clicks, n_error, setProps, src } = props;
    const antdProps = cleanAntdProps(props as unknown as Record<string, unknown>);
    delete (antdProps as Record<string, unknown>).n_error;
    const Component = AntdAvatar as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...antdProps}
            src={renderDashSlot(src)}
            icon={renderDashSlot(icon)}
            onClick={() => setProps?.({ n_clicks: (n_clicks || 0) + 1 })}
            onError={() => {
                setProps?.({ n_error: (n_error || 0) + 1 });
                return true;
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Avatar;
