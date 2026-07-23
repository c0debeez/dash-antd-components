import React from "react";
import AntdConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import zhCN from "antd/locale/zh_CN";
import { ConfigProviderProps } from "props/antd";
import { normalizeAntdLocale, renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

const normalizeTheme = (theme: unknown) => {
    if (!theme || typeof theme !== "object") {
        return theme;
    }

    const themeConfig = theme as Record<string, unknown>;
    const { mode, ...antdThemeConfig } = themeConfig;
    const normalizeAlgorithm = (algorithm: unknown): unknown => {
        if (Array.isArray(algorithm)) return algorithm.map(normalizeAlgorithm);
        if (algorithm === "dark") return antdTheme.darkAlgorithm;
        if (algorithm === "compact") return antdTheme.compactAlgorithm;
        if (algorithm === "default") return antdTheme.defaultAlgorithm;
        return algorithm;
    };

    if (mode === "system") {
        const dark = typeof window !== "undefined" && window.matchMedia("(prefers-color-scheme: dark)").matches;
        return { ...antdThemeConfig, algorithm: dark ? antdTheme.darkAlgorithm : antdTheme.defaultAlgorithm };
    }
    if (mode === "dark" || mode === "light") {
        return {
            ...antdThemeConfig,
            algorithm: mode === "dark" ? antdTheme.darkAlgorithm : antdTheme.defaultAlgorithm,
        };
    }
    if (themeConfig.algorithm) {
        return { ...antdThemeConfig, algorithm: normalizeAlgorithm(themeConfig.algorithm) };
    }

    return antdThemeConfig;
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
    const { children, loading_state } = props;
    const Component = AntdConfigProvider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolvedProps = resolveAntdProps(props as unknown as Record<string, unknown>);

    return (
        <Component
            {...resolvedProps}
            locale={normalizeAntdLocale(resolvedProps.locale) || zhCN}
            theme={normalizeTheme((props as unknown as { theme?: unknown }).theme)}
            button={normalizeButtonConfig(resolvedProps.button)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default ConfigProvider;
