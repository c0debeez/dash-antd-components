import { useEffect, useEffectEvent, useLayoutEffect, useRef } from "react";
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
    const openedRef = useRef(false);

    const confirms = useRef(n_confirm ?? 0);
    const cancels = useRef(n_cancel ?? 0);
    const dialogs = useRef(new Set<{ destroy: () => void }>());
    useLayoutEffect(() => {
        confirms.current = n_confirm ?? 0;
    }, [n_confirm]);
    useLayoutEffect(() => {
        cancels.current = n_cancel ?? 0;
    }, [n_cancel]);
    useLayoutEffect(() => {
        const active = dialogs.current;
        return () => {
            openedRef.current = false;
            const pending = [...active];
            active.clear();
            pending.forEach((dialog) => dialog.destroy());
        };
    }, []);
    const respond = useEffectEvent((confirmed: boolean) => {
        setProps?.(
            confirmed ? { confirmed, n_confirm: ++confirms.current } : { confirmed, n_cancel: ++cancels.current }
        );
    });

    useEffect(() => {
        if (!open) {
            openedRef.current = false;
            return;
        }
        if (openedRef.current) return;
        openedRef.current = true;
        setProps?.({ open: false });
        const method = api[type] || api.confirm;
        const active = dialogs.current;
        const dialog = method({
            ...resolveAntdProps(props as unknown as Record<string, unknown>),
            title: renderDashSlot(title),
            content: renderDashSlot(content),
            icon: renderDashSlot(icon),
            okText: renderDashSlot(okText),
            cancelText: renderDashSlot(cancelText),
            onOk: () => {
                if (active.delete(dialog)) respond(true);
            },
            onCancel: () => {
                if (active.delete(dialog)) respond(false);
            },
            afterClose: () => {
                active.delete(dialog);
            },
        });
        active.add(dialog);
    }, [api, props, cancelText, content, icon, n_cancel, n_confirm, okText, open, setProps, title, type]);

    return contextHolder;
};

export default ModalConfirm;
