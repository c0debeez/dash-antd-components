import { useContext, useEffect, useMemo, useRef } from "react";
import AntdAppContext from "antd/es/app/context";
import useMessage from "antd/es/message/useMessage";
import { MessageProps } from "props/antd";
import { renderDashSlot } from "utils/antd";
import { resolveProp } from "utils/funcs";

/** Message */
const Message = (props: MessageProps) => {
    const {
        className,
        classNames,
        content,
        duration,
        icon,
        maxCount,
        messageKey,
        n_clicks,
        n_closes,
        n_messages,
        operation = "open",
        pauseOnHover,
        rtl,
        setProps,
        stack,
        style,
        styles,
        top,
        type = "info",
    } = props;
    const app = useContext(AntdAppContext);
    const resolvedClassNames = useMemo(
        () => resolveProp(classNames, { props }),
        // Dash output counters must not recreate the holder and reopen a notice.
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [classNames]
    );
    const resolvedStyles = useMemo(
        () => resolveProp(styles, { props }),
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [styles]
    );
    const config = useMemo(
        () => ({ top, maxCount, rtl, stack, pauseOnHover, classNames: resolvedClassNames, styles: resolvedStyles }),
        [maxCount, pauseOnHover, resolvedClassNames, resolvedStyles, rtl, stack, top]
    );
    const [localApi, contextHolder] = useMessage(config);
    const api = typeof app.message?.open === "function" ? app.message : localApi;
    const counters = useRef({ clicks: n_clicks || 0, closes: n_closes || 0 });
    const setPropsRef = useRef(setProps);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        counters.current.clicks = Math.max(counters.current.clicks, n_clicks || 0);
        counters.current.closes = Math.max(counters.current.closes, n_closes || 0);
    }, [n_clicks, n_closes]);

    useEffect(() => {
        if (operation === "destroy") {
            api.destroy(messageKey);
            return;
        }
        if (content === undefined || content === null) return;
        api.open({
            content: renderDashSlot(content),
            type,
            key: messageKey,
            duration,
            icon: renderDashSlot(icon),
            pauseOnHover,
            className,
            style,
            classNames: resolvedClassNames,
            styles: resolvedStyles,
            onClick: () => {
                counters.current.clicks += 1;
                setPropsRef.current?.({ n_clicks: counters.current.clicks });
            },
            onClose: () => {
                counters.current.closes += 1;
                setPropsRef.current?.({ n_closes: counters.current.closes });
            },
        });
    }, [
        api,
        className,
        content,
        duration,
        icon,
        messageKey,
        n_messages,
        operation,
        pauseOnHover,
        style,
        resolvedClassNames,
        resolvedStyles,
        type,
    ]);

    return contextHolder;
};

export default Message;
