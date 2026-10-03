import { useEffect, useMemo, useRef } from "react";
import AntdApp from "antd/es/app";
import notification from "antd/es/notification";
import { NotificationProps } from "props/feedback";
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
        getContainer,
        icon,
        maxCount,
        n_close,
        n_clicks,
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
    const resolvedGetContainer = useMemo(() => {
        const value = resolveProp(getContainer, { props });
        if (typeof value === "string") {
            return () => document.querySelector<HTMLElement>(value) ?? document.body;
        }
        return value as (() => HTMLElement) | undefined;
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [getContainer]);
    const config = useMemo(
        () => ({
            top,
            bottom,
            maxCount,
            rtl,
            stack,
            pauseOnHover,
            placement,
            getContainer: resolvedGetContainer,
            classNames: resolvedClassNames,
            styles: resolvedStyles,
        }),
        [
            bottom,
            maxCount,
            pauseOnHover,
            placement,
            resolvedClassNames,
            resolvedGetContainer,
            resolvedStyles,
            rtl,
            stack,
            top,
        ]
    );
    const appApi = AntdApp.useApp();
    const [localApi, contextHolder] = notification.useNotification(config);
    const hasAppNotification = typeof appApi.notification?.open === "function";
    const useLocalApi =
        !hasAppNotification || [top, bottom, maxCount, rtl, stack, getContainer].some((value) => value !== undefined);
    const api = useLocalApi ? localApi : appApi.notification;
    const counters = useRef({ clicks: n_clicks || 0, closes: n_close || 0 });

    useEffect(() => {
        counters.current.clicks = Math.max(counters.current.clicks, n_clicks || 0);
        counters.current.closes = Math.max(counters.current.closes, n_close || 0);
    }, [n_clicks, n_close]);

    useEffect(() => {
        if (operation === undefined || operation === null) return;
        setProps?.({ operation: null });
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
            ...(duration !== undefined ? { duration } : {}),
            ...(placement !== undefined ? { placement } : {}),
            icon: renderDashSlot(icon),
            closeIcon: renderDashSlot(closeIcon),
            ...(resolvedClosable !== undefined ? { closable: resolvedClosable } : {}),
            ...(showProgress !== undefined ? { showProgress } : {}),
            ...(pauseOnHover !== undefined ? { pauseOnHover } : {}),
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
                setProps?.({ n_close: counters.current.closes });
            },
        });
    }, [
        actions,
        api,
        className,
        closeIcon,
        description,
        duration,
        icon,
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

    return useLocalApi ? contextHolder : null;
};

export default Notification;
