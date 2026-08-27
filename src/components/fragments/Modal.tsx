import React from "react";
import AntdModal from "antd/es/modal";
import { ModalProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

/** Modal */
const Modal = (props: ModalProps) => {
    const {
        cancelText,
        children,
        closeIcon,
        footer,
        loading_state,
        n_after_close,
        n_cancel,
        n_confirm,
        okText,
        open,
        setProps,
        title,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const resolvedFooter = resolved.footer;
    const Component = AntdModal as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            open={open}
            title={renderDashSlot(title)}
            footer={typeof resolvedFooter === "function" ? resolvedFooter : renderDashSlot(footer as React.ReactNode)}
            okText={renderDashSlot(okText)}
            cancelText={renderDashSlot(cancelText)}
            closeIcon={renderDashSlot(closeIcon)}
            onOk={() => setProps?.({ open: false, n_confirm: (n_confirm || 0) + 1 })}
            onCancel={() => {
                setProps?.({ open: false, n_cancel: (n_cancel || 0) + 1 });
            }}
            afterClose={() => setProps?.({ n_after_close: (n_after_close || 0) + 1 })}
            afterOpenChange={(nextOpen: boolean) => {
                if (nextOpen !== open) setProps?.({ open: nextOpen });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Modal;
