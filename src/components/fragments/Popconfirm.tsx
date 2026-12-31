import React, { useRef, useState } from "react";
import AntdPopconfirm from "antd/es/popconfirm";
import { PopconfirmProps } from "props/feedback";
import { renderDashSlot, renderRefableChild, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

function popupContainer(selector: string) {
    try {
        return document.querySelector<HTMLElement>(selector) ?? document.body;
    } catch {
        return document.body;
    }
}

/** Popconfirm */
const Popconfirm = (props: PopconfirmProps) => {
    const { closeOnConfirm = true, defaultOpen = false, ...rest } = props;
    const { cancelText, children, icon, loading_state, n_cancel, n_confirm, okText, open, setProps } = rest;
    const resolved = resolveAntdProps(rest as unknown as Record<string, unknown>);
    const container = resolved.getPopupContainer;
    // AntD closes internally before onOpenChange, even on the first default-open confirmation.
    const [localOpen, setLocalOpen] = useState(defaultOpen);
    const Component = AntdPopconfirm as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const suppressNextClose = useRef(false);

    return (
        <Component
            {...resolved}
            open={open ?? localOpen}
            getPopupContainer={typeof container === "string" ? () => popupContainer(container) : container}
            title={renderDashSlot(resolved.title as React.ReactNode)}
            description={renderDashSlot(resolved.description as React.ReactNode)}
            icon={renderDashSlot(icon)}
            okText={renderDashSlot(okText)}
            cancelText={renderDashSlot(cancelText)}
            onConfirm={() => {
                suppressNextClose.current = !closeOnConfirm;
                setProps?.({
                    ...(closeOnConfirm ? { open: false } : {}),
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
                if (open == null) setLocalOpen(nextOpen);
                setProps?.({ open: nextOpen });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderRefableChild(children)}
        </Component>
    );
};

export default Popconfirm;
