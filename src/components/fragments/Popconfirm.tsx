import React from "react";
import AntdPopconfirm from "antd/es/popconfirm";
import { PopconfirmProps } from "props/antd";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => {
    const {
        cancelText,
        children,
        description,
        icon,
        loading_state,
        n_cancels,
        n_confirms,
        n_open_changes,
        n_popup_clicks,
        okText,
        open,
        setProps,
        title,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdPopconfirm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            open={open}
            title={renderDashSlot(title)}
            description={renderDashSlot(description)}
            icon={renderDashSlot(icon)}
            okText={renderDashSlot(okText)}
            cancelText={renderDashSlot(cancelText)}
            onConfirm={() =>
                setProps?.({
                    open: false,
                    n_confirms: (n_confirms || 0) + 1,
                    n_open_changes: (n_open_changes || 0) + 1,
                })
            }
            onCancel={() =>
                setProps?.({ open: false, n_cancels: (n_cancels || 0) + 1, n_open_changes: (n_open_changes || 0) + 1 })
            }
            onOpenChange={(nextOpen: boolean) =>
                setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 })
            }
            onPopupClick={() => setProps?.({ n_popup_clicks: (n_popup_clicks || 0) + 1 })}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </Component>
    );
};

export default Popconfirm;
