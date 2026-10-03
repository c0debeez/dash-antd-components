import { useEffect, useRef } from "react";
import AntdApp from "antd/es/app";
import AntdModal from "antd/es/modal";
import { ModalConfirmProps } from "props/feedback";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

/** Functional modal bridge */
const ModalConfirm = (props: ModalConfirmProps) => {
    const { cancelText, content, icon, n_cancel, n_confirm, okText, open, setProps, title, type = "confirm" } = props;
    const appApi = AntdApp.useApp();
    const [localApi, contextHolder] = AntdModal.useModal();
    const api = typeof appApi.modal?.confirm === "function" ? appApi.modal : localApi;
    const propsRef = useRef(props);
    const apiRef = useRef(api);
    const openedRef = useRef(false);

    propsRef.current = props;
    apiRef.current = api;

    useEffect(() => {
        if (!open) {
            openedRef.current = false;
            return;
        }
        if (openedRef.current) return;
        openedRef.current = true;
        setProps?.({ open: false });
        const currentProps = propsRef.current;
        const method = apiRef.current[type] || apiRef.current.confirm;
        method({
            ...resolveAntdProps(currentProps as unknown as Record<string, unknown>),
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
    }, [cancelText, content, icon, n_cancel, n_confirm, okText, open, setProps, title, type]);

    return contextHolder;
};

export default ModalConfirm;
