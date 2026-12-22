import { useEffect, useMemo, useRef } from "react";
import AntdApp from "antd/es/app";
import AntdMessage from "antd/es/message";
import type { ConfigOptions as MessageConfigOptions } from "antd/es/message/interface";
import { MessageProps } from "props/feedback";
import { renderDashSlot } from "utils/antd";
import { getContextPath, getLayoutProps } from "utils/dash3";
import { resolveProp } from "utils/funcs";

/** Message */
const Message = (props: MessageProps) => {
    const {
        className,
        classNames,
        config,
        content,
        duration,
        icon,
        n_close,
        n_clicks,
        operation,
        pauseOnHover,
        setProps,
        style,
        styles,
        type,
    } = props;
    const componentPath = getContextPath();
    const layoutProps = getLayoutProps(
        componentPath,
        (props as MessageProps & { _dashprivate_layout?: { props?: Record<string, unknown> } })._dashprivate_layout
    );
    const noticeKey = layoutProps.key as string | number | undefined;
    const appApi = AntdApp.useApp();
    const resolvedConfig = useMemo<MessageConfigOptions | undefined>(() => {
        if (config === undefined) return undefined;
        const value = resolveProp(config, { props }) as typeof config;
        if (typeof value?.getContainer !== "string") return value as unknown as MessageConfigOptions;
        const selector = value.getContainer;
        return {
            ...value,
            getContainer: () => document.querySelector<HTMLElement>(selector) ?? document.body,
        } as MessageConfigOptions;
        // Dash output counters must not recreate the configured holder and reopen a notice.
        // eslint-disable-next-line react-hooks/exhaustive-deps
    }, [config]);
    const [localApi, contextHolder] = AntdMessage.useMessage(resolvedConfig);
    const hasAppMessage = typeof appApi.message?.open === "function";
    const useLocalApi = config !== undefined || !hasAppMessage;
    const api = useLocalApi ? localApi : appApi.message;
    const resolvedClassNames = useMemo(
        () => resolveProp(classNames, { props }) as typeof classNames,
        // Dash output counters must not recreate a function prop and reopen a notice.
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [classNames]
    );
    const resolvedStyles = useMemo(
        () => resolveProp(styles, { props }) as typeof styles,
        // eslint-disable-next-line react-hooks/exhaustive-deps
        [styles]
    );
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
        if (content === undefined || content === null) return;
        const notice = [
            content,
            type,
            noticeKey,
            duration,
            icon,
            pauseOnHover,
            className,
            style,
            resolvedClassNames,
            resolvedStyles,
        ] as const;
        if (operation === "destroy") {
            lastNoticeRef.current = notice;
            return;
        }
        if (lastNoticeRef.current?.every((value, index) => Object.is(value, notice[index]))) return;
        lastNoticeRef.current = notice;
        api.open({
            content: renderDashSlot(content),
            type,
            key: noticeKey,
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
                setPropsRef.current?.({ n_close: counters.current.closes });
            },
        });
    }, [
        api,
        className,
        content,
        duration,
        icon,
        noticeKey,
        operation,
        pauseOnHover,
        style,
        resolvedClassNames,
        resolvedStyles,
        type,
    ]);

    return useLocalApi ? contextHolder : null;
};

export default Message;
