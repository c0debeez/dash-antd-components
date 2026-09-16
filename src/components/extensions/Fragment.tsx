import React, { useContext, useEffect, useMemo, useRef } from "react";
import ConfigProvider from "antd/es/config-provider";
import antdTheme from "antd/es/theme";
import { FragmentProps } from "props/extensions/Fragment";
import { sanitizeForDash } from "utils/antd";

const { useToken } = antdTheme;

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
const Fragment = ({ setProps, children }: FragmentProps) => {
    const { token: _token } = useToken();
    const config = useContext(ConfigProvider.ConfigContext);
    const token = useMemo(() => sanitizeForDash(_token) as FragmentProps["token"], [_token]);
    const locale = normalizeLocaleName(config.locale?.locale);
    const theme = isDarkColor(_token.colorBgContainer) ? "dark" : "light";
    const serializedConfig = JSON.stringify({ token, locale, theme });
    const previousConfig = useRef("");
    const setPropsRef = useRef(setProps);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        if (serializedConfig !== previousConfig.current) {
            previousConfig.current = serializedConfig;
            setPropsRef.current?.({ token, locale, theme });
        }
    }, [locale, serializedConfig, theme, token]);

    return <>{children}</>;
};

export default Fragment;
