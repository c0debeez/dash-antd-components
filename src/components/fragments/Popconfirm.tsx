import React, { useRef } from "react";
import AntdPopconfirm from "antd/es/popconfirm";
import { PopconfirmProps } from "props/feedback";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => {
    const {
        cancelText,
        children,
        icon,
        loading_state,
        n_cancel,
        n_confirm,
        n_popup_clicks,
        okButtonProps,
        okText,
        open,
        setProps,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdPopconfirm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const retainOpenAfterConfirm =
        okButtonProps !== null &&
        typeof okButtonProps === "object" &&
        Object.prototype.hasOwnProperty.call(okButtonProps, "loading");
    const suppressNextClose = useRef(false);

    return (
        <Component
            {...resolved}
            open={open}
            title={renderDashSlot(resolved.title as React.ReactNode)}
            description={renderDashSlot(resolved.description as React.ReactNode)}
            icon={renderDashSlot(icon)}
            okText={renderDashSlot(okText)}
            cancelText={renderDashSlot(cancelText)}
            onConfirm={() => {
                suppressNextClose.current = retainOpenAfterConfirm;
                setProps?.({
                    ...(retainOpenAfterConfirm ? {} : { open: false }),
                    n_confirm: (n_confirm ?? 0) + 1,
                });
            }}
            onCancel={() => {
                setProps?.({ open: false, n_cancel: (n_cancel ?? 0) + 1 });
            }}
            onOpenChange={(nextOpen: boolean) => {
                if (!nextOpen && suppressNextClose.current) {
                    suppressNextClose.current = false;
                    return;
                }
                setProps?.({ open: nextOpen });
            }}
            onPopupClick={() => {
                setProps?.({ n_popup_clicks: (n_popup_clicks ?? 0) + 1 });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </Component>
    );
};

export default Popconfirm;
