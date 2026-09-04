import { useEffect, useState } from "react";
import type { Locale } from "antd/es/locale";
import enUS from "antd/es/locale/en_US";
import zhCN from "antd/es/locale/zh_CN";
import "dayjs/locale/zh-cn";
import { LAZY_ANTD_LOCALE_LOADERS } from "utils/localeLoaders";

export const SUPPORTED_ANTD_LOCALE_NAMES = [
    "ar_EG",
    "az_AZ",
    "bg_BG",
    "bn_BD",
    "by_BY",
    "ca_ES",
    "cs_CZ",
    "da_DK",
    "de_DE",
    "el_GR",
    "en_GB",
    "en_US",
    "es_ES",
    "es_US",
    "et_EE",
    "eu_ES",
    "fa_IR",
    "fi_FI",
    "fr_BE",
    "fr_CA",
    "fr_FR",
    "ga_IE",
    "gl_ES",
    "he_IL",
    "hi_IN",
    "hr_HR",
    "hu_HU",
    "hy_AM",
    "id_ID",
    "is_IS",
    "it_IT",
    "ja_JP",
    "ka_GE",
    "kk_KZ",
    "km_KH",
    "kmr_IQ",
    "kn_IN",
    "ko_KR",
    "ku_IQ",
    "lt_LT",
    "lv_LV",
    "mk_MK",
    "ml_IN",
    "mn_MN",
    "mr_IN",
    "ms_MY",
    "my_MM",
    "nb_NO",
    "ne_NP",
    "nl_BE",
    "nl_NL",
    "pl_PL",
    "pt_BR",
    "pt_PT",
    "ro_RO",
    "ru_RU",
    "si_LK",
    "sk_SK",
    "sl_SI",
    "sq_AL",
    "sr_RS",
    "sv_SE",
    "ta_IN",
    "th_TH",
    "tk_TK",
    "tr_TR",
    "uk_UA",
    "ur_PK",
    "uz_UZ",
    "vi_VN",
    "zh_CN",
    "zh_HK",
    "zh_TW",
] as const;

export type AntdLocaleName = (typeof SUPPORTED_ANTD_LOCALE_NAMES)[number];

const SUPPORTED_LOCALE_SET = new Set<string>(SUPPORTED_ANTD_LOCALE_NAMES);
const NORMALIZED_LOCALE_NAMES = SUPPORTED_ANTD_LOCALE_NAMES.reduce<Record<string, AntdLocaleName>>((result, name) => {
    result[name.toLowerCase().replace("_", "-")] = name;
    return result;
}, {});

const LANGUAGE_LOCALE_NAMES = SUPPORTED_ANTD_LOCALE_NAMES.reduce<Record<string, AntdLocaleName | undefined>>(
    (result, name) => {
        const language = name.split("_")[0].toLowerCase();
        result[language] = result[language] && result[language] !== name ? undefined : name;
        return result;
    },
    {}
);

Object.assign(LANGUAGE_LOCALE_NAMES, {
    en: "en_US",
    fr: "fr_FR",
    nl: "nl_NL",
    pt: "pt_PT",
    zh: "zh_CN",
});

const loadedLocales = new Map<AntdLocaleName, Locale>([
    ["en_US", enUS],
    ["zh_CN", zhCN],
]);
const pendingLocales = new Map<AntdLocaleName, Promise<Locale>>();

export const DEFAULT_ANTD_LOCALE = zhCN;

export const normalizeAntdLocaleName = (locale: string): AntdLocaleName | undefined => {
    const normalizedName = locale.trim().toLowerCase().replace("_", "-");
    return (
        NORMALIZED_LOCALE_NAMES[normalizedName] ||
        (!normalizedName.includes("-") ? LANGUAGE_LOCALE_NAMES[normalizedName] : undefined)
    );
};

export const normalizeAntdLocale = (locale: unknown): Locale | undefined => {
    if (!locale) return undefined;
    if (typeof locale !== "string") return locale as Locale;

    const localeName = normalizeAntdLocaleName(locale);
    return localeName ? loadedLocales.get(localeName) : undefined;
};

export const loadAntdLocale = (locale: unknown): Promise<Locale | undefined> => {
    if (!locale || typeof locale !== "string") {
        return Promise.resolve(normalizeAntdLocale(locale));
    }

    const localeName = normalizeAntdLocaleName(locale);
    if (!localeName || !SUPPORTED_LOCALE_SET.has(localeName)) {
        return Promise.resolve(undefined);
    }

    const loadedLocale = loadedLocales.get(localeName);
    if (loadedLocale) {
        return Promise.resolve(loadedLocale);
    }

    const pendingLocale = pendingLocales.get(localeName);
    if (pendingLocale) {
        return pendingLocale;
    }

    const loader = LAZY_ANTD_LOCALE_LOADERS[localeName as keyof typeof LAZY_ANTD_LOCALE_LOADERS];
    if (!loader) {
        return Promise.resolve(undefined);
    }

    const promise = loader()
        .then((loadedLocale) => {
            loadedLocales.set(localeName, loadedLocale);
            pendingLocales.delete(localeName);
            return loadedLocale;
        })
        .catch((error: unknown) => {
            pendingLocales.delete(localeName);
            throw error;
        });

    pendingLocales.set(localeName, promise);
    return promise;
};

export const useAntdLocale = (locale: unknown): Locale | undefined => {
    const immediateLocale = normalizeAntdLocale(locale);
    const [loadedLocale, setLoadedLocale] = useState<Locale | undefined>(immediateLocale);

    useEffect(() => {
        let active = true;

        if (immediateLocale) {
            setLoadedLocale(immediateLocale);
            return () => {
                active = false;
            };
        }

        loadAntdLocale(locale).then(
            (nextLocale) => {
                if (active) setLoadedLocale(nextLocale);
            },
            () => {
                if (active) setLoadedLocale(undefined);
            }
        );

        return () => {
            active = false;
        };
    }, [immediateLocale, locale]);

    return immediateLocale || loadedLocale;
};
