import { useContext, useEffect } from "react";
import AntdAppContext from "antd/es/app/context";
import useModal from "antd/es/modal/useModal";
import { ModalConfirmProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

/** Functional modal bridge */
const ModalConfirm = (props: ModalConfirmProps) => {
    const { cancelText, content, icon, n_cancel, n_confirm, okText, open, setProps, title, type = "confirm" } = props;
    const app = useContext(AntdAppContext);
    const [localApi, contextHolder] = useModal();
    const api = typeof app.modal?.confirm === "function" ? app.modal : localApi;

    useEffect(() => {
        if (!open) return;
        setProps?.({ open: false });
        const method = api[type] || api.confirm;
        method({
            ...resolveAntdProps(props as unknown as Record<string, unknown>),
            title: renderDashSlot(title),
            content: renderDashSlot(content),
            icon: renderDashSlot(icon),
            okText: renderDashSlot(okText),
            cancelText: renderDashSlot(cancelText),
            onOk: () => {
                setProps?.({ confirmed: true, n_confirm: (n_confirm || 0) + 1 });
            },
            onCancel: () => {
                setProps?.({ confirmed: false, n_cancel: (n_cancel || 0) + 1 });
            },
        });
    }, [api, cancelText, content, icon, n_cancel, n_confirm, okText, open, props, setProps, title, type]);

    return contextHolder;
};

export default ModalConfirm;
