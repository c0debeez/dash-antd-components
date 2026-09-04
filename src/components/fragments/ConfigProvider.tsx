import React from "react";
import AntdConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import { ConfigProviderProps } from "props/other";
import { normalizeRenderProp, renderDashSlot, resolveAntdProps, useAntdLocale } from "utils/antd";
import { DEFAULT_ANTD_LOCALE } from "utils/locales";

const normalizeTheme = (theme: unknown) => {
    if (!theme || typeof theme !== "object") {
        return theme;
    }

    const themeConfig = theme as Record<string, unknown>;
    const normalizeAlgorithm = (algorithm: unknown): unknown => {
        if (Array.isArray(algorithm)) return algorithm.map(normalizeAlgorithm);
        if (algorithm === "dark") return antdTheme.darkAlgorithm;
        if (algorithm === "compact") return antdTheme.compactAlgorithm;
        if (algorithm === "default") return antdTheme.defaultAlgorithm;
        return algorithm;
    };

    if (themeConfig.algorithm) {
        return { ...themeConfig, algorithm: normalizeAlgorithm(themeConfig.algorithm) };
    }

    return themeConfig;
};

const normalizeButtonConfig = (button: unknown) => {
    if (!button || typeof button !== "object") {
        return button;
    }

    const config = button as Record<string, unknown>;
    return {
        ...config,
        loadingIcon: config.loadingIcon ? renderDashSlot(config.loadingIcon as React.ReactNode) : config.loadingIcon,
    };
};

/** ConfigProvider */
const ConfigProvider = (props: ConfigProviderProps) => {
    const providerProps = { ...props };
    delete providerProps.children;
    delete providerProps.id;
    const Component = AntdConfigProvider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolvedProps = resolveAntdProps(providerProps as unknown as Record<string, unknown>);
    resolvedProps.renderEmpty = normalizeRenderProp(resolvedProps.renderEmpty, ["props", "renderEmpty"], true);
    const locale = useAntdLocale(props.locale) || DEFAULT_ANTD_LOCALE;

    return (
        <Component
            {...resolvedProps}
            locale={locale}
            theme={normalizeTheme(resolvedProps.theme)}
            button={normalizeButtonConfig(resolvedProps.button)}
        >
            {renderDashSlot(props.children)}
        </Component>
    );
};

export default ConfigProvider;
