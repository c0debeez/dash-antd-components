import React, { useEffect, useRef } from "react";
import AntdPopconfirm from "antd/es/popconfirm";
import { PopconfirmProps } from "props/antd";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => {
    const {
        cancelText,
        children,
        icon,
        loading_state,
        n_cancels,
        n_confirms,
        n_popup_clicks,
        okButtonProps,
        okText,
        open,
        setProps,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdPopconfirm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const counters = useRef({
        cancels: n_cancels || 0,
        confirms: n_confirms || 0,
        popupClicks: n_popup_clicks || 0,
    });
    const retainOpenAfterConfirm =
        okButtonProps !== null &&
        typeof okButtonProps === "object" &&
        Object.prototype.hasOwnProperty.call(okButtonProps, "loading");
    const suppressNextClose = useRef(false);

    useEffect(() => {
        counters.current.cancels = Math.max(counters.current.cancels, n_cancels || 0);
        counters.current.confirms = Math.max(counters.current.confirms, n_confirms || 0);
        counters.current.popupClicks = Math.max(counters.current.popupClicks, n_popup_clicks || 0);
    }, [n_cancels, n_confirms, n_popup_clicks]);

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
                counters.current.confirms += 1;
                suppressNextClose.current = retainOpenAfterConfirm;
                setProps?.({
                    ...(retainOpenAfterConfirm ? {} : { open: false }),
                    n_confirms: counters.current.confirms,
                });
            }}
            onCancel={() => {
                counters.current.cancels += 1;
                setProps?.({ open: false, n_cancels: counters.current.cancels });
            }}
            onOpenChange={(nextOpen: boolean) => {
                if (!nextOpen && suppressNextClose.current) {
                    suppressNextClose.current = false;
                    return;
                }
                setProps?.({ open: nextOpen });
            }}
            onPopupClick={() => {
                counters.current.popupClicks += 1;
                setProps?.({ n_popup_clicks: counters.current.popupClicks });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </Component>
    );
};

export default Popconfirm;
