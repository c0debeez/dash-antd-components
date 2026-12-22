import { useEffect, useMemo, useRef } from "react";
import AntdApp from "antd/es/app";
import notification from "antd/es/notification";
import isEqual from "lodash/isEqual";
import { NotificationProps } from "props/feedback";
import { renderDashSlot } from "utils/antd";
import { getContextPath, getLayoutProps } from "utils/dash3";
import { resolveProp } from "utils/funcs";

type NotificationArgs = Parameters<ReturnType<typeof notification.useNotification>[0]["open"]>[0];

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
    const componentPath = getContextPath();
    const layoutProps = getLayoutProps(
        componentPath,
        (props as NotificationProps & { _dashprivate_layout?: { props?: Record<string, unknown> } })._dashprivate_layout
    );
    const noticeKey = notificationKey ?? (layoutProps.key == null ? undefined : String(layoutProps.key));
    const resolvedClassNames = useMemo(
        () => resolveProp(classNames, { props }) as NotificationArgs["classNames"],
        // Dash output counters must not recreate the holder and reopen a notice.
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [classNames]
    );
    const resolvedStyles = useMemo(
        () => resolveProp(styles, { props }) as NotificationArgs["styles"],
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
    const setPropsRef = useRef(setProps);
    const lastNoticeRef = useRef<readonly unknown[] | null>(null);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        counters.current.clicks = Math.max(counters.current.clicks, n_clicks || 0);
        counters.current.closes = Math.max(counters.current.closes, n_close || 0);
    }, [n_clicks, n_close]);

    useEffect(() => {
        if (operation !== "destroy") return;
        setPropsRef.current?.({ operation: null });
        api.destroy(noticeKey);
    }, [api, noticeKey, operation]);

    useEffect(() => {
        if (title === undefined || title === null) return;
        const notice = [
            title,
            description,
            actions,
            type,
            noticeKey,
            duration,
            placement,
            icon,
            closeIcon,
            resolvedClosable,
            showProgress,
            pauseOnHover,
            role,
            className,
            style,
            resolvedClassNames,
            resolvedStyles,
        ] as const;
        if (operation === "destroy") {
            lastNoticeRef.current = notice;
            return;
        }
        if (operation === null) return;
        if (operation === "open") {
            setPropsRef.current?.({ operation: null });
        } else if (lastNoticeRef.current && isEqual(lastNoticeRef.current, notice)) {
            return;
        }
        lastNoticeRef.current = notice;
        api.open({
            title: renderDashSlot(title),
            description: renderDashSlot(description),
            actions: renderDashSlot(actions),
            type,
            key: noticeKey,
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
                setPropsRef.current?.({ n_clicks: counters.current.clicks });
            },
            onClose: () => {
                counters.current.closes += 1;
                setPropsRef.current?.({ n_close: counters.current.closes });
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
        noticeKey,
        operation,
        pauseOnHover,
        placement,
        role,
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
