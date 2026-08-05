import { useEffect, useMemo, useRef } from "react";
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
        operation,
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
    const resolvedClosable = useMemo(
        () => resolveProp(closable, { props }),
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [closable]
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
    const counters = useRef({ clicks: n_clicks || 0, closes: n_closes || 0 });
    const lastNotificationCount = useRef(0);

    useEffect(() => {
        counters.current.clicks = Math.max(counters.current.clicks, n_clicks || 0);
        counters.current.closes = Math.max(counters.current.closes, n_closes || 0);
    }, [n_clicks, n_closes]);

    useEffect(() => {
        if (operation === "destroy") {
            localApi.destroy(notificationKey);
            return;
        }
        if (title === undefined || title === null) return;
        if (n_notifications !== undefined) {
            if (n_notifications <= lastNotificationCount.current) return;
            lastNotificationCount.current = n_notifications;
        } else if (operation !== "open") {
            return;
        }
        localApi.open({
            title: renderDashSlot(title),
            description: renderDashSlot(description),
            actions: renderDashSlot(actions),
            type,
            key: notificationKey,
            duration,
            placement,
            icon: renderDashSlot(icon),
            closeIcon: renderDashSlot(closeIcon),
            closable: resolvedClosable ?? true,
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
        className,
        closeIcon,
        description,
        duration,
        icon,
        localApi,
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
        resolvedClosable,
        resolvedStyles,
        title,
        type,
    ]);

    return contextHolder;
};

export default Notification;
