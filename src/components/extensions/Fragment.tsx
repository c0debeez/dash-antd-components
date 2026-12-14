import React, { useContext, useEffect, useMemo, useRef } from "react";
import ConfigProvider from "antd/es/config-provider";
import Grid from "antd/es/grid";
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
    const screens = Grid.useBreakpoint();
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
    const tokenSignature = useMemo(() => JSON.stringify(token), [token]);
    const screensSignature = useMemo(() => JSON.stringify(screens), [screens]);
    const breakpointsSignature = useMemo(() => JSON.stringify(activeBreakpoints), [activeBreakpoints]);
    const previousConfig = useRef<Record<string, unknown>>({});
    const setPropsRef = useRef(setProps);

    useEffect(() => {
        setPropsRef.current = setProps;
    }, [setProps]);

    useEffect(() => {
        const signatures = {
            token: tokenSignature,
            hashId,
            locale,
            theme,
            screens: screensSignature,
            activeBreakpoints: breakpointsSignature,
        };
        const values = { token, hashId, locale, theme, screens, activeBreakpoints };
        const updates: Record<string, unknown> = {};
        for (const key of Object.keys(signatures) as Array<keyof typeof signatures>) {
            if (key === "screens" || key === "activeBreakpoints") {
                if (!Object.keys(screens).length || (refreshOnChange === false && key in previousConfig.current))
                    continue;
            }
            if (signatures[key] !== previousConfig.current[key]) {
                updates[key] = values[key];
                previousConfig.current[key] = signatures[key];
            }
        }
        if (Object.keys(updates).length) {
            setPropsRef.current?.(updates);
        }
    }, [
        activeBreakpoints,
        breakpointsSignature,
        hashId,
        locale,
        refreshOnChange,
        screens,
        screensSignature,
        theme,
        token,
        tokenSignature,
    ]);

    return <>{children}</>;
};

export default Fragment;
