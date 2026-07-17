import React from "react";
import AntdConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import zhCN from "antd/locale/zh_CN";
import { ConfigProviderProps } from "props/antd";
import { renderDashSlot, resolveAntdProps } from "utils/antd";
import { getLoadingState } from "utils/dash3";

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

    if (themeConfig.algorithm) return { ...themeConfig, algorithm: normalizeAlgorithm(themeConfig.algorithm) };

    return theme;
};

/** ConfigProvider */
const ConfigProvider = (props: ConfigProviderProps) => {
    const { children, loading_state } = props;
    const Component = AntdConfigProvider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any

    return (
        <Component
            {...resolveAntdProps(props as unknown as Record<string, unknown>)}
            locale={(props as unknown as { locale?: unknown }).locale || zhCN}
            theme={normalizeTheme((props as unknown as { theme?: unknown }).theme)}
            data-dash-is-loading={getLoadingState(loading_state) || undefined}
        >
            {renderDashSlot(children)}
        </Component>
    );
};

export default ConfigProvider;
