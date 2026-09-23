import React, { useContext, useEffect, useMemo, useRef } from "react";
import ConfigProvider from "antd/es/config-provider";
import useBreakpoint from "antd/es/grid/hooks/useBreakpoint";
import antdTheme from "antd/es/theme";
import { FragmentProps } from "props/extensions/Fragment";
import { sanitizeForDash } from "utils/antd";

const normalizeLocaleName = (value: unknown) => {
    if (typeof value !== "string" || !value) return "zh_CN";
    const [language, region] = value.replace("-", "_").split("_");
    return region ? `${language.toLowerCase()}_${region.toUpperCase()}` : language.toLowerCase();
};

const isDarkColor = (value: unknown) => {
    if (typeof value !== "string") return false;
    const color = value.trim();
    const hex = color.match(/^#([\da-f]{3}|[\da-f]{6})$/i)?.[1];
    const rgb = color.match(/^rgba?\(\s*([\d.]+)[,\s]+([\d.]+)[,\s]+([\d.]+)/i);
    let channels: number[] | undefined;
    if (hex) {
        const expanded =
            hex.length === 3
                ? hex
                      .split("")
                      .map((part) => part + part)
                      .join("")
                : hex;
        channels = [0, 2, 4].map((index) => Number.parseInt(expanded.slice(index, index + 2), 16));
    } else if (rgb) {
        channels = rgb.slice(1, 4).map(Number);
    }
    if (!channels?.every(Number.isFinite)) return false;
    const [red, green, blue] = channels;
    return red * 0.2126 + green * 0.7152 + blue * 0.0722 < 128;
};

/** DOM-free container that exposes the nearest Ant Design theme tokens to Dash. */
const Fragment = ({ setProps, children, tokenKeys, refreshOnChange }: FragmentProps) => {
    const { hashId, token: rawToken } = antdTheme.useToken();
    const screens = useBreakpoint(refreshOnChange);
    const config = useContext(ConfigProvider.ConfigContext);
    const token = useMemo(() => {
        const selectedToken =
            tokenKeys === undefined
                ? rawToken
                : Object.fromEntries(
                      tokenKeys
                          .filter((key) => Object.prototype.hasOwnProperty.call(rawToken, key))
                          .map((key) => [key, rawToken[key as keyof typeof rawToken]])
                  );
        return sanitizeForDash(selectedToken) as NonNullable<FragmentProps["token"]>;
    }, [rawToken, tokenKeys]);
    const activeBreakpoints = useMemo(
        () =>
            Object.entries(screens)
                .filter(([, active]) => active)
                .map(([breakpoint]) => breakpoint),
        [screens]
    );
    const locale = normalizeLocaleName(config.locale?.locale);
    const theme = isDarkColor(rawToken.colorBgContainer) ? "dark" : "light";
    const serializedConfig = JSON.stringify({ token, hashId, locale, theme, screens });
    const previousConfig = useRef("");
    const setPropsRef = useRef(setProps);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        if (serializedConfig !== previousConfig.current) {
            previousConfig.current = serializedConfig;
            setPropsRef.current?.({ token, hashId, locale, theme, screens, activeBreakpoints });
        }
    }, [activeBreakpoints, hashId, locale, screens, serializedConfig, theme, token]);

    return <>{children}</>;
};

export default Fragment;
