import { findLocaleKeys, flattenTranslations, getLocaleKey, hasRegisteredLocale } from "@videojs/core/i18n";

// Replaces Video.js's built-in loader. Chunk names match Ant Design/Day.js by language.
const loaders = {
    ar: () => import(/* webpackChunkName: "async-locale-ar" */ "@videojs/core/i18n/locales/ar"),
    az: () => import(/* webpackChunkName: "async-locale-az" */ "@videojs/core/i18n/locales/az"),
    bg: () => import(/* webpackChunkName: "async-locale-bg" */ "@videojs/core/i18n/locales/bg"),
    bn: () => import(/* webpackChunkName: "async-locale-bn" */ "@videojs/core/i18n/locales/bn"),
    ca: () => import(/* webpackChunkName: "async-locale-ca" */ "@videojs/core/i18n/locales/ca"),
    cs: () => import(/* webpackChunkName: "async-locale-cs" */ "@videojs/core/i18n/locales/cs"),
    da: () => import(/* webpackChunkName: "async-locale-da" */ "@videojs/core/i18n/locales/da"),
    de: () => import(/* webpackChunkName: "async-locale-de" */ "@videojs/core/i18n/locales/de"),
    el: () => import(/* webpackChunkName: "async-locale-el" */ "@videojs/core/i18n/locales/el"),
    es: () => import(/* webpackChunkName: "async-locale-es" */ "@videojs/core/i18n/locales/es"),
    et: () => import(/* webpackChunkName: "async-locale-et" */ "@videojs/core/i18n/locales/et"),
    eu: () => import(/* webpackChunkName: "async-locale-eu" */ "@videojs/core/i18n/locales/eu"),
    fa: () => import(/* webpackChunkName: "async-locale-fa" */ "@videojs/core/i18n/locales/fa"),
    fi: () => import(/* webpackChunkName: "async-locale-fi" */ "@videojs/core/i18n/locales/fi"),
    fr: () => import(/* webpackChunkName: "async-locale-fr" */ "@videojs/core/i18n/locales/fr"),
    gl: () => import(/* webpackChunkName: "async-locale-gl" */ "@videojs/core/i18n/locales/gl"),
    he: () => import(/* webpackChunkName: "async-locale-he" */ "@videojs/core/i18n/locales/he"),
    hi: () => import(/* webpackChunkName: "async-locale-hi" */ "@videojs/core/i18n/locales/hi"),
    hr: () => import(/* webpackChunkName: "async-locale-hr" */ "@videojs/core/i18n/locales/hr"),
    hu: () => import(/* webpackChunkName: "async-locale-hu" */ "@videojs/core/i18n/locales/hu"),
    id: () => import(/* webpackChunkName: "async-locale-id" */ "@videojs/core/i18n/locales/id"),
    it: () => import(/* webpackChunkName: "async-locale-it" */ "@videojs/core/i18n/locales/it"),
    ja: () => import(/* webpackChunkName: "async-locale-ja" */ "@videojs/core/i18n/locales/ja"),
    ko: () => import(/* webpackChunkName: "async-locale-ko" */ "@videojs/core/i18n/locales/ko"),
    lt: () => import(/* webpackChunkName: "async-locale-lt" */ "@videojs/core/i18n/locales/lt"),
    lv: () => import(/* webpackChunkName: "async-locale-lv" */ "@videojs/core/i18n/locales/lv"),
    mr: () => import(/* webpackChunkName: "async-locale-mr" */ "@videojs/core/i18n/locales/mr"),
    nb: () => import(/* webpackChunkName: "async-locale-nb" */ "@videojs/core/i18n/locales/nb"),
    nl: () => import(/* webpackChunkName: "async-locale-nl" */ "@videojs/core/i18n/locales/nl"),
    ne: () => import(/* webpackChunkName: "async-locale-ne" */ "@videojs/core/i18n/locales/ne"),
    pl: () => import(/* webpackChunkName: "async-locale-pl" */ "@videojs/core/i18n/locales/pl"),
    "pt-br": () => import(/* webpackChunkName: "async-locale-pt" */ "@videojs/core/i18n/locales/pt-BR"),
    "pt-pt": () => import(/* webpackChunkName: "async-locale-pt" */ "@videojs/core/i18n/locales/pt-PT"),
    ro: () => import(/* webpackChunkName: "async-locale-ro" */ "@videojs/core/i18n/locales/ro"),
    ru: () => import(/* webpackChunkName: "async-locale-ru" */ "@videojs/core/i18n/locales/ru"),
    sk: () => import(/* webpackChunkName: "async-locale-sk" */ "@videojs/core/i18n/locales/sk"),
    sl: () => import(/* webpackChunkName: "async-locale-sl" */ "@videojs/core/i18n/locales/sl"),
    sr: () => import(/* webpackChunkName: "async-locale-sr" */ "@videojs/core/i18n/locales/sr"),
    sv: () => import(/* webpackChunkName: "async-locale-sv" */ "@videojs/core/i18n/locales/sv"),
    th: () => import(/* webpackChunkName: "async-locale-th" */ "@videojs/core/i18n/locales/th"),
    tr: () => import(/* webpackChunkName: "async-locale-tr" */ "@videojs/core/i18n/locales/tr"),
    uk: () => import(/* webpackChunkName: "async-locale-uk" */ "@videojs/core/i18n/locales/uk"),
    vi: () => import(/* webpackChunkName: "async-locale-vi" */ "@videojs/core/i18n/locales/vi"),
    "zh-cn": () => import(/* webpackChunkName: "async-locale-zh" */ "@videojs/core/i18n/locales/zh-CN"),
    "zh-tw": () => import(/* webpackChunkName: "async-locale-zh" */ "@videojs/core/i18n/locales/zh-TW"),
    pt: () => import(/* webpackChunkName: "async-locale-pt" */ "@videojs/core/i18n/locales/pt"),
    zh: () => import(/* webpackChunkName: "async-locale-zh" */ "@videojs/core/i18n/locales/zh"),
};

export async function loadLocale(tag: string) {
    if (hasRegisteredLocale(tag)) return undefined;
    for (const chainTag of findLocaleKeys(tag)) {
        if (hasRegisteredLocale(chainTag)) return undefined;
        const load = loaders[getLocaleKey(chainTag) as keyof typeof loaders];
        if (load) return flattenTranslations((await load()).default);
    }
    return undefined;
}
