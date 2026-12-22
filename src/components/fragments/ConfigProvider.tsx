import React from "react";
import AntdConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import { ConfigProviderProps } from "props/other";
import {
    normalizeInputSlots,
    normalizeRenderProp,
    renderDashSlot,
    renderDashSlotAtPath,
    resolveAntdProps,
    useAntdLocale,
} from "utils/antd";
import { getContextPath } from "utils/dash3";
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

const normalizeButtonConfig = (button: unknown, componentPath: unknown[]) => {
    if (!button || typeof button !== "object") {
        return button;
    }

    const config = button as Record<string, unknown>;
    return {
        ...config,
        loadingIcon: config.loadingIcon
            ? renderDashSlotAtPath(config.loadingIcon as React.ReactNode, [
                  ...componentPath,
                  "props",
                  "button",
                  "loadingIcon",
              ])
            : config.loadingIcon,
    };
};

/** ConfigProvider */
const ConfigProvider = (props: ConfigProviderProps) => {
    const providerProps = { ...props };
    delete providerProps.children;
    delete providerProps.id;
    const componentPath = getContextPath();
    const Component = AntdConfigProvider as React.ComponentType<any>; // eslint-disable-line @typescript-eslint/no-explicit-any
    const resolvedProps = resolveAntdProps(providerProps as unknown as Record<string, unknown>, componentPath);
    for (const key of [
        "input",
        "inputNumber",
        "textArea",
        "mentions",
        "select",
        "autoComplete",
        "cascader",
        "treeSelect",
        "datePicker",
        "rangePicker",
        "timePicker",
    ]) {
        const config = resolvedProps[key];
        if (config && typeof config === "object") {
            resolvedProps[key] = normalizeInputSlots(config as Record<string, unknown>, [
                ...componentPath,
                "props",
                key,
            ]);
        }
    }
    resolvedProps.renderEmpty =
        typeof resolvedProps.renderEmpty === "function"
            ? normalizeRenderProp(resolvedProps.renderEmpty, undefined)
            : normalizeRenderProp(resolvedProps.renderEmpty, [...componentPath, "props", "renderEmpty"], true);
    const locale = useAntdLocale(props.locale) || DEFAULT_ANTD_LOCALE;

    return (
        <Component
            {...resolvedProps}
            locale={locale}
            theme={normalizeTheme(resolvedProps.theme)}
            button={normalizeButtonConfig(resolvedProps.button, componentPath)}
        >
            {renderDashSlot(props.children)}
        </Component>
    );
};

export default ConfigProvider;
