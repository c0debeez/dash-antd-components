import { useContext, useEffect } from "react";
import AntdAppContext from "antd/es/app/context";
import useModal from "antd/es/modal/useModal";
import { ModalConfirmProps } from "props/antd";
import { cleanAntdProps, renderDashSlot } from "utils/antd";

/** Functional modal bridge */
const ModalConfirm = (props: ModalConfirmProps) => {
    const {
        cancelText,
        content,
        icon,
        n_cancels,
        n_confirms,
        n_modals,
        okText,
        setProps,
        title,
        type = "confirm",
    } = props;
    const app = useContext(AntdAppContext);
    const [localApi, contextHolder] = useModal();
    const api = typeof app.modal?.confirm === "function" ? app.modal : localApi;

    useEffect(() => {
        if (!n_modals) return;
        const method = api[type] || api.confirm;
        method({
            ...cleanAntdProps(props as unknown as Record<string, unknown>),
            title: renderDashSlot(title),
            content: renderDashSlot(content),
            icon: renderDashSlot(icon),
            okText: renderDashSlot(okText),
            cancelText: renderDashSlot(cancelText),
            onOk: () => setProps?.({ confirmed: true, n_confirms: (n_confirms || 0) + 1 }),
            onCancel: () => setProps?.({ confirmed: false, n_cancels: (n_cancels || 0) + 1 }),
        });
        // Counter outputs must not retrigger the functional modal.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [api, cancelText, content, icon, n_modals, okText, setProps, title, type]);

    return contextHolder;
};

export default ModalConfirm;
