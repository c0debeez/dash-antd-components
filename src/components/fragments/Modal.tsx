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
        n_after_closes,
        n_cancels,
        n_confirms,
        n_open_changes,
        okText,
        open,
        setProps,
        title,
    } = props;
    const resolved = resolveAntdProps(props as unknown as Record<string, unknown>);
    const Component = AntdModal as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolved}
            open={open}
            title={renderDashSlot(title)}
            footer={renderDashSlot(footer)}
            okText={renderDashSlot(okText)}
            cancelText={renderDashSlot(cancelText)}
            closeIcon={renderDashSlot(closeIcon)}
            onOk={() => setProps?.({ n_confirms: (n_confirms || 0) + 1 })}
            onCancel={() =>
                setProps?.({ open: false, n_cancels: (n_cancels || 0) + 1, n_open_changes: (n_open_changes || 0) + 1 })
            }
            afterClose={() => setProps?.({ n_after_closes: (n_after_closes || 0) + 1 })}
            afterOpenChange={(nextOpen: boolean) => {
                if (nextOpen !== open) setProps?.({ open: nextOpen, n_open_changes: (n_open_changes || 0) + 1 });
            }}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default Modal;
