import { useContext, useEffect, useMemo, useRef } from "react";
import AntdAppContext from "antd/es/app/context";
import useNotification from "antd/es/notification/useNotification";
import { NotificationProps } from "props/antd";
import { renderDashSlot } from "utils/antd";
import { resolveProp } from "utils/funcs";

/** Notification */
const Notification = (props: NotificationProps) => {
    const {
        actions,
        bottom,
        className,
        classNames,
        closable,
        closeIcon,
        description,
        duration,
        icon,
        maxCount,
        n_clicks,
        n_closes,
        n_notifications,
        notificationKey,
        operation = "open",
        pauseOnHover,
        placement,
        role,
        rtl,
        setProps,
        showProgress,
        stack,
        style,
        styles,
        title,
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
        () => ({
            top,
            bottom,
            maxCount,
            rtl,
            stack,
            pauseOnHover,
            placement,
            classNames: resolvedClassNames,
            styles: resolvedStyles,
        }),
        [bottom, maxCount, pauseOnHover, placement, resolvedClassNames, resolvedStyles, rtl, stack, top]
    );
    const [localApi, contextHolder] = useNotification(config);
    const api = typeof app.notification?.open === "function" ? app.notification : localApi;
    const counters = useRef({ clicks: n_clicks || 0, closes: n_closes || 0 });

    useEffect(() => {
        counters.current.clicks = Math.max(counters.current.clicks, n_clicks || 0);
        counters.current.closes = Math.max(counters.current.closes, n_closes || 0);
    }, [n_clicks, n_closes]);

    useEffect(() => {
        if (operation === "destroy") {
            api.destroy(notificationKey);
            return;
        }
        if (title === undefined || title === null) return;
        api.open({
            title: renderDashSlot(title),
            description: renderDashSlot(description),
            actions: renderDashSlot(actions),
            type,
            key: notificationKey,
            duration,
            placement,
            icon: renderDashSlot(icon),
            closeIcon: renderDashSlot(closeIcon),
            closable,
            showProgress,
            pauseOnHover,
            role,
            className,
            style,
            classNames: resolvedClassNames,
            styles: resolvedStyles,
            onClick: () => {
                counters.current.clicks += 1;
                setProps?.({ n_clicks: counters.current.clicks });
            },
            onClose: () => {
                counters.current.closes += 1;
                setProps?.({ n_closes: counters.current.closes });
            },
        });
    }, [
        actions,
        api,
        className,
        closable,
        closeIcon,
        description,
        duration,
        icon,
        n_notifications,
        notificationKey,
        operation,
        pauseOnHover,
        placement,
        role,
        setProps,
        showProgress,
        style,
        resolvedClassNames,
        resolvedStyles,
        title,
        type,
    ]);

    return contextHolder;
};

export default Notification;
