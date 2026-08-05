import { useContext, useEffect, useRef } from "react";
import AntdAppContext from "antd/es/app/context";
import useModal from "antd/es/modal/useModal";
import { ModalConfirmProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";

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
    const lastTrigger = useRef(0);
    const counters = useRef({ confirms: n_confirms || 0, cancels: n_cancels || 0 });

    useEffect(() => {
        counters.current.confirms = Math.max(counters.current.confirms, n_confirms || 0);
        counters.current.cancels = Math.max(counters.current.cancels, n_cancels || 0);
    }, [n_cancels, n_confirms]);

    useEffect(() => {
        if (!n_modals || n_modals <= lastTrigger.current) return;
        lastTrigger.current = n_modals;
        const method = api[type] || api.confirm;
        method({
            ...resolveAntdProps(props as unknown as Record<string, unknown>),
            title: renderDashSlot(title),
            content: renderDashSlot(content),
            icon: renderDashSlot(icon),
            okText: renderDashSlot(okText),
            cancelText: renderDashSlot(cancelText),
            onOk: () => {
                counters.current.confirms += 1;
                setProps?.({ confirmed: true, n_confirms: counters.current.confirms });
            },
            onCancel: () => {
                counters.current.cancels += 1;
                setProps?.({ confirmed: false, n_cancels: counters.current.cancels });
            },
        });
        // Counter outputs must not retrigger the functional modal.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [api, cancelText, content, icon, n_modals, okText, setProps, title, type]);

    return contextHolder;
};

export default ModalConfirm;
