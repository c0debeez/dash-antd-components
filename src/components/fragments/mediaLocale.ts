import ConfigProvider from "antd/es/config-provider";
import { useContext } from "react";
import { DEFAULT_ANTD_LOCALE, normalizeAntdLocaleName } from "utils/locales";
import "@videojs/react/i18n/locales/zh-CN/register";

const supportedMediaLocale = (value?: string): string | undefined => {
    const locale = value?.trim();
    return locale && normalizeAntdLocaleName(locale) ? locale.replace(/_/g, "-") : undefined;
};

export const useMediaLocale = (lang?: string): string => {
    const { locale } = useContext(ConfigProvider.ConfigContext);
    return supportedMediaLocale(lang) || supportedMediaLocale(locale?.locale) || DEFAULT_ANTD_LOCALE.locale;
};
